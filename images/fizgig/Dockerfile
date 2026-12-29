# syntax=docker/dockerfile:1
ARG BASE_IMAGE=ghcr.io/delfianto/python-cuda:13.5.1
ARG UV_VERSION=0.14.0

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv

FROM oven/bun:1.5.0-slim AS webui-build
# The Vue content mapper runs in Node during the TypeScript build.
COPY --from=node:26.15.1-bookworm-slim /usr/local/bin/node /usr/local/bin/node
# The Node 26 executable links against libatomic, which Bun's image omits.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /build/webui
COPY webui/package.json webui/bun.lock ./
RUN bun install --frozen-lockfile
COPY webui/ ./
RUN bun run build

FROM ${BASE_IMAGE} AS fizgig-source
ARG UPSTREAM_COMMIT=HEAD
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

FROM ${BASE_IMAGE}
LABEL org.opencontainers.image.title="Fizgig" \
    org.opencontainers.image.source="https://github.com/delfianto/container-builds" \
    org.opencontainers.image.description="Fizgig with Linear-dark WebUI, read-only local manifests and offline model workers"

COPY --from=uv /uv /uvx /usr/local/bin/

RUN apt-get -o Acquire::Retries=3 update \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        curl libsm6 libxext6 libxrender1 fontconfig fonts-dejavu-core fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# Copy only dependency inputs before installing so upstream source changes can reuse this layer.
COPY --from=fizgig-source /opt/Fizgig/requirements.txt /opt/Fizgig/uv_install_deps.py /tmp/fizgig-deps/
RUN --mount=type=cache,target=/root/.cache/uv \
    apt-get -o Acquire::Retries=3 update \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends g++ make \
    && uv pip install --python "${VIRTUAL_ENV}/bin/python" "uv==$(uv --version | cut -d ' ' -f 2)" \
    && python /tmp/fizgig-deps/uv_install_deps.py /tmp/fizgig-deps/requirements.txt "${VIRTUAL_ENV}" \
    && uv pip check --python "${VIRTUAL_ENV}/bin/python" \
    && apt-get purge -y --auto-remove g++ make \
    && rm -rf /var/lib/apt/lists/*

COPY docker/mcp-requirements.txt /tmp/mcp-requirements.txt
RUN --mount=type=cache,target=/root/.cache/uv \
    uv venv --seed --python "$(readlink -f "${VIRTUAL_ENV}/bin/python")" /opt/fizgig-mcp \
    && uv pip install --python /opt/fizgig-mcp/bin/python -r /tmp/mcp-requirements.txt \
    && uv pip check --python /opt/fizgig-mcp/bin/python

COPY --from=fizgig-source /opt/Fizgig /opt/Fizgig
COPY --from=fizgig-source /etc/fizgig-upstream-revision /etc/fizgig-upstream-revision
COPY mcp/src /opt/fizgig-local
COPY --from=webui-build /build/webui/dist /opt/fizgig-webui
COPY docker/fizgig-local.pth /tmp/fizgig-local.pth
COPY docker/entrypoint.sh /entrypoint.sh
RUN python3 -c 'import pathlib,site,shutil; shutil.copy("/tmp/fizgig-local.pth", pathlib.Path(site.getsitepackages()[0]) / "fizgig-local.pth")' \
    && chmod +x /entrypoint.sh \
    && mkdir -p /workspace/user_data /workspace/models /opt/Fizgig/user_data \
    && ln -s /workspace/models /opt/Fizgig/user_data/models
ENV FIZGIG_OFFLINE=1 FIZGIG_POD=0 FIZGIG_HOME=/workspace \
    PIP_NO_CACHE_DIR=1 INSIGHTFACE_HOME=/workspace/.insightface XDG_CACHE_HOME=/workspace/.cache \
    FIZGIG_USER_DATA=/workspace/user_data \
    FIZGIG_MODEL_CATALOG=/etc/fizgig/models.json \
    FIZGIG_WEBUI_DIST=/opt/fizgig-webui \
    PYTHONPATH=/opt/Fizgig/src:/opt/fizgig-local \
    HF_HOME=/workspace/.cache/huggingface \
    HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
# The repository-root fizgig.py shadows the package for python -c/-m imports.
WORKDIR /workspace
ARG UPSTREAM_COMMIT=HEAD
LABEL io.github.delfianto.fizgig.upstream-revision="${UPSTREAM_COMMIT}"
# Catch upstream preference/registry and WebUI gateway changes before publishing; no model loads.
RUN test -f /opt/fizgig-webui/index.html \
    && test "$(python3 --version)" = "$(/opt/fizgig-mcp/bin/python --version)" \
    && python3 -c 'from fizgig.web import server; from fizgig.families.registry import get; assert callable(server.main); assert {f.pref_key for f in get("krea2").model_files} >= {"krea2_raw_dit", "krea2_vae", "krea2_text_encoder"}' \
    && /opt/fizgig-mcp/bin/python -c 'from fizgig_mcp import server, webui; assert callable(server.main) and callable(webui.main)'
EXPOSE 8081
EXPOSE 8083
ENTRYPOINT ["/entrypoint.sh"]
CMD []
