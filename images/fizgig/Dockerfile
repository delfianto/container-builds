# syntax=docker/dockerfile:1
ARG BASE_IMAGE=ubuntu:26.04
ARG UV_VERSION=0.13.14

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv

FROM oven/bun:1-slim AS webui-build
# The Vue content mapper runs in Node during the TypeScript build.
COPY --from=node:26.15.0-bookworm-slim /usr/local/bin/node /usr/local/bin/node
# The Node 26 executable links against libatomic, which Bun's image omits.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /build/webui
COPY webui/package.json webui/bun.lock ./
RUN bun install --frozen-lockfile
COPY webui/ ./
RUN bun run build

FROM ${BASE_IMAGE} AS runtime-base
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    INSIGHTFACE_HOME=/workspace/.insightface XDG_CACHE_HOME=/workspace/.cache
# Triton needs gcc and libc headers at runtime. Managed Python supplies Python.h.
RUN apt-get -o Acquire::Retries=3 update \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        ca-certificates curl git gcc libc6-dev \
        libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 \
        fontconfig fonts-dejavu-core fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

FROM runtime-base AS python-build
ARG UPSTREAM_COMMIT=HEAD
ARG PYTHON_VERSION=3.14.10
ARG UV_VERSION
ENV UV_PYTHON_INSTALL_DIR=/opt/python UV_NO_CACHE=1 PATH="/usr/local/bin:${PATH}"
COPY --from=uv /uv /usr/local/bin/uv
# Build source distributions when an upstream pin does not have a wheel.
RUN apt-get update \
    && apt-get install -y --no-install-recommends g++ make \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/Fizgig
RUN git init . \
    && git remote add origin https://github.com/shootthesound/Fizgig.git \
    && if [ -z "$UPSTREAM_COMMIT" ] || [ "$UPSTREAM_COMMIT" = "HEAD" ]; then \
        git fetch --depth 1 origin HEAD \
        && git checkout --detach FETCH_HEAD; \
    else \
        test "${#UPSTREAM_COMMIT}" -eq 40 \
        && case "$UPSTREAM_COMMIT" in *[!0-9a-f]*) exit 1 ;; esac \
        && git fetch --depth 1 origin "$UPSTREAM_COMMIT" \
        && git checkout --detach FETCH_HEAD \
        && test "$(git rev-parse HEAD)" = "$UPSTREAM_COMMIT"; \
    fi \
    && git rev-parse HEAD > /etc/fizgig-upstream-revision

COPY docker/mcp-requirements.txt /tmp/mcp-requirements.txt
RUN uv python install --no-bin "${PYTHON_VERSION}" \
    && uv venv --clear --seed --managed-python --python "${PYTHON_VERSION}" /opt/venv \
    && uv pip install --python /opt/venv/bin/python "uv==${UV_VERSION}" \
    && /opt/venv/bin/python uv_install_deps.py requirements.txt /opt/venv \
    && uv venv --clear --seed --managed-python --python "${PYTHON_VERSION}" /opt/fizgig-mcp \
    && uv pip install --python /opt/fizgig-mcp/bin/python -r /tmp/mcp-requirements.txt \
    && uv pip check --python /opt/venv/bin/python \
    && uv pip check --python /opt/fizgig-mcp/bin/python

FROM runtime-base
ARG UPSTREAM_COMMIT=HEAD
LABEL org.opencontainers.image.title="Fizgig" \
    org.opencontainers.image.source="https://github.com/delfianto/container-builds" \
    org.opencontainers.image.description="Fizgig with Linear-dark WebUI, read-only local manifests and offline model workers" \
    io.github.delfianto.fizgig.upstream-revision="${UPSTREAM_COMMIT}"

COPY --from=python-build /opt/python /opt/python
COPY --from=python-build /opt/venv /opt/venv
COPY --from=python-build /opt/fizgig-mcp /opt/fizgig-mcp
COPY --from=python-build /opt/Fizgig /opt/Fizgig
COPY --from=python-build /etc/fizgig-upstream-revision /etc/fizgig-upstream-revision
ENV VIRTUAL_ENV=/opt/venv PATH="/opt/venv/bin:${PATH}"
COPY mcp/src /opt/fizgig-local
COPY --from=webui-build /build/webui/dist /opt/fizgig-webui
COPY docker/fizgig-local.pth /tmp/fizgig-local.pth
COPY docker/entrypoint.sh /entrypoint.sh
RUN python3 -c 'import pathlib,site,shutil; shutil.copy("/tmp/fizgig-local.pth", pathlib.Path(site.getsitepackages()[0]) / "fizgig-local.pth")' \
    && chmod +x /entrypoint.sh \
    && mkdir -p /workspace/user_data /workspace/models /opt/Fizgig/user_data \
    && ln -s /workspace/models /opt/Fizgig/user_data/models
ENV FIZGIG_OFFLINE=1 FIZGIG_POD=0 FIZGIG_HOME=/workspace \
    FIZGIG_USER_DATA=/workspace/user_data \
    FIZGIG_MODEL_CATALOG=/etc/fizgig/models.json \
    FIZGIG_WEBUI_DIST=/opt/fizgig-webui \
    PYTHONPATH=/opt/Fizgig/src:/opt/fizgig-local \
    HF_HOME=/workspace/.cache/huggingface \
    HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
# The repository-root fizgig.py shadows the package for python -c/-m imports.
WORKDIR /workspace
# Catch upstream preference/registry and WebUI gateway changes before publishing; no model loads.
RUN test -f /opt/fizgig-webui/index.html \
    && test "$(python3 --version)" = "$(/opt/fizgig-mcp/bin/python --version)" \
    && python3 -c 'from fizgig.web import server; from fizgig.families.registry import get; assert callable(server.main); assert {f.pref_key for f in get("krea2").model_files} >= {"krea2_raw_dit", "krea2_vae", "krea2_text_encoder"}' \
    && /opt/fizgig-mcp/bin/python -c 'from fizgig_mcp import server, webui; assert callable(server.main) and callable(webui.main)'
EXPOSE 8081
EXPOSE 8083
ENTRYPOINT ["/entrypoint.sh"]
CMD []
