# syntax=docker/dockerfile:1.7

ARG BASE_IMAGE=ghcr.io/delfianto/python-cuda:13.5.1

FROM ${BASE_IMAGE} AS comfy-source
ARG COMFYUI_REPOSITORY=https://github.com/Comfy-Org/ComfyUI.git
ARG COMFYUI_REF=latest-stable
ENV COMFYUI_DIR=/opt/ComfyUI
COPY --chmod=755 resolve-comfy-ref.py /usr/local/bin/comfy-resolve-ref

RUN git init "${COMFYUI_DIR}" \
    && git -C "${COMFYUI_DIR}" remote add origin "${COMFYUI_REPOSITORY}" \
    && resolved_ref="$(python3 /usr/local/bin/comfy-resolve-ref "${COMFYUI_REPOSITORY}" "${COMFYUI_REF}")" \
    && git -C "${COMFYUI_DIR}" fetch --depth=1 origin "${resolved_ref}" \
    && git -C "${COMFYUI_DIR}" checkout --detach FETCH_HEAD

FROM ${BASE_IMAGE}

ENV COMFYUI_DIR=/opt/ComfyUI \
    HF_HOME=/var/cache/huggingface \
    TORCH_HOME=/var/cache/torch \
    UV_CACHE_DIR=/var/cache/uv \
    UV_LINK_MODE=copy

# Host CachyOS Proton supplies Wine/DXVK/vkd3d/NVAPI through a read-only bind.
# Keep Linux libraries in the Ubuntu image and Wine state in a separate prefix.
# MediaPipe's native library links against EGL and OpenGL ES, even for CPU tasks.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential ffmpeg git-lfs ninja-build \
        libegl1 libgles2 \
        xvfb xauth vulkan-tools libvulkan1 \
        libx11-6 libxext6 libxrender1 libxrandr2 libxi6 libxcursor1 libxinerama1 \
        libfontconfig1 libfreetype6 fonts-liberation libasound2t64 libpulse0 \
    && rm -rf /var/lib/apt/lists/*

# Proton's bootstrap also invokes its 32-bit loader, even for a 64-bit prefix.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libc6-i386 lib32gcc-s1 \
    && rm -rf /var/lib/apt/lists/*

RUN dpkg --add-architecture i386 \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        libfreetype6:i386 libfontconfig1:i386 libx11-6:i386 libxext6:i386 \
        libxrender1:i386 libxrandr2:i386 libxi6:i386 libxcursor1:i386 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR ${COMFYUI_DIR}
COPY --from=comfy-source /opt/ComfyUI/requirements.txt /opt/ComfyUI/manager_requirements.txt ./

# The shared runtime supplies the pinned CUDA-enabled Torch packages.
RUN --mount=type=cache,target=/var/cache/uv \
    uv pip install --python "${VIRTUAL_ENV}/bin/python" \
        -r requirements.txt -r manager_requirements.txt \
    && uv pip check --python "${VIRTUAL_ENV}/bin/python" \
    && sha256sum requirements.txt manager_requirements.txt \
       | sha256sum | cut -d ' ' -f 1 > /opt/comfy-requirements.sha256

COPY --from=comfy-source /opt/ComfyUI/ ./
COPY --from=comfy-source /usr/local/bin/comfy-resolve-ref /usr/local/bin/
COPY --chmod=755 docker-entrypoint.sh /usr/local/bin/comfy-entrypoint

RUN mkdir -p \
        /data/models \
        /data/input \
        /data/output \
        /data/user \
        /data/custom_nodes \
        /data/temp \
        /var/cache/huggingface \
        /var/cache/torch

ARG COMFYUI_REF=latest-stable
ARG COMFYUI_VERSION=latest
ARG BASE_DIGEST
ENV COMFYUI_REF=${COMFYUI_REF} \
    COMFYUI_VERSION=${COMFYUI_VERSION} \
    COMFYUI_AUTO_UPDATE=false
LABEL org.opencontainers.image.version=${COMFYUI_VERSION} \
      org.opencontainers.image.source="https://github.com/delfianto/container-builds" \
      org.opencontainers.image.base.digest=${BASE_DIGEST}

EXPOSE 8188

ENTRYPOINT ["/usr/local/bin/comfy-entrypoint"]
CMD ["python", "main.py", "--listen", "0.0.0.0", "--port", "8188", "--base-directory", "/data", "--database-url", "sqlite:////data/user/comfyui.db", "--enable-manager", "--reserve-vram", "2.0"]
