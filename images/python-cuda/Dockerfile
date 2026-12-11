# syntax=docker/dockerfile:1
ARG CUDA_IMAGE=nvidia/cuda:13.5.1-base-ubuntu26.04
ARG UV_VERSION=0.13.14

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv
FROM scratch AS python-download
ADD --checksum=sha256:0b9ef755f65422bcdeb65c026727c0ef06aa13106620799ba007358fd5097efb \
    https://github.com/astral-sh/python-build-standalone/releases/download/20261210/cpython-3.14.11%2B20261210-x86_64-unknown-linux-gnu-install_only.tar.gz \
    /python.tar.gz

FROM ${CUDA_IMAGE}
LABEL org.opencontainers.image.title="Python CUDA base" \
      org.opencontainers.image.source="https://github.com/delfianto/container-builds" \
      org.opencontainers.image.description="Python and CUDA-enabled PyTorch for ComfyUI and Fizgig"

ENV PYTHONUNBUFFERED=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH=/opt/venv/bin:$PATH

# Both applications use native extensions. Triton also requires a C compiler at runtime.
RUN apt-get -o Acquire::Retries=3 update \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        ca-certificates git gcc libc6-dev libgl1 libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=uv /uv /uvx /usr/local/bin/
COPY torch-constraints.txt /opt/torch-constraints.txt
RUN --mount=type=bind,from=python-download,source=/python.tar.gz,target=/tmp/python.tar.gz \
    mkdir -p /opt/python \
    && tar -xzf /tmp/python.tar.gz -C /opt/python --strip-components=1
RUN --mount=type=cache,target=/root/.cache/uv \
    uv venv --python /opt/python/bin/python3 --seed "${VIRTUAL_ENV}" \
    && uv pip install --python "${VIRTUAL_ENV}/bin/python" \
        -r /opt/torch-constraints.txt --index-url https://download.pytorch.org/whl/cu134 \
    && uv pip check --python "${VIRTUAL_ENV}/bin/python" \
    && python -c 'import torch, torchaudio, torchvision; assert torch.version.cuda == "13.4"'

# Keep app installs on the CUDA wheel set already provided by this image.
ENV UV_CONSTRAINT=/opt/torch-constraints.txt
