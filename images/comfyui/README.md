# comfyui-docker

Multi-stage Docker builds and Docker Buildx Bake configuration for ComfyUI runtime and the official local API proxy.

Built images:
- **`ghcr.io/delfianto/comfyui-app:latest`** (and version tags, e.g. `:0.43.0`): ComfyUI application runtime, bundled stable release, Proton DLSS compatibility support.
- **`ghcr.io/delfianto/comfyui-proxy:latest`** (and `:0.1.6`): Official local API proxy exposing Comfy API v2 for SDK integration.

ComfyUI shares [`ghcr.io/delfianto/python-cuda:13.5.1`](../../docs/python-cuda.md) with Fizgig.

## Directory Layout

```
.
├── build.sh                  # Release resolution & build entrypoint
├── docker-bake.hcl           # Multi-target Buildx Bake definition
├── Dockerfile                # ComfyUI runtime build
├── Dockerfile.proxy          # Official local API proxy build
├── docker-entrypoint.sh      # ComfyUI runtime entrypoint
├── entrypoint-proxy.sh       # Local API proxy entrypoint
├── init-dlss-prefix.sh       # Proton DLSS prefix initializer
├── resolve-comfy-ref.py      # Upstream release resolver
├── smoke-test-proxy.py       # Proxy and SDK validation script
├── .dockerignore
└── README.md
```

## Building Images

Build settings are configured with sane defaults in `docker-bake.hcl`. Optional local overrides can be placed in `.env.local`.

```bash
# Build both ComfyUI runtime and API proxy for the latest stable ComfyUI release
./build.sh

# Build a specific ComfyUI release version
./build.sh --version v0.3.60

# Build only the official local API proxy
./build.sh proxy

# Inspect bake targets without building
./build.sh --print

# Validate Dockerfiles without exporting images
./build.sh --check
```

## Targets in `docker-bake.hcl`

| Target | Dockerfile | Output Tags | Description |
|---|---|---|---|
| `comfyui` | `Dockerfile` | `ghcr.io/delfianto/comfyui-app:latest`, `:X.Y.Z` | ComfyUI runtime with Proton DLSS |
| `proxy` | `Dockerfile.proxy` | `ghcr.io/delfianto/comfyui-proxy:latest`, `:0.1.6` | Official local API proxy (v2 API) |

## Testing

With ComfyUI and the proxy running, test the API proxy and SDK connectivity:

```bash
python3 smoke-test-proxy.py
```

## MediaPipe runtime libraries

The ComfyUI application image installs `libegl1` and `libgles2`. MediaPipe's native library requires both `libEGL.so.1` and `libGLESv2.so.2`, including when running CPU tasks.

If an older image reports either library missing, rebuild the application image and recreate the ComfyUI container:

```bash
./build.sh comfyui
```

This change does not require rebuilding the CUDA/PyTorch base. A temporary installation inside an existing container (`apt-get update && apt-get install -y --no-install-recommends libegl1 libgles2`) is lost when that container is recreated.

## GitHub Actions & Automated GHCR Publishing

The repository includes [ComfyUI workflow](../../.github/workflows/comfyui.yml) which automates checking and building images:

- **Automated Check**: Scheduled every 6 hours via GitHub Actions cron.
- **Release Detection**: Resolves upstream `Comfy-Org/ComfyUI`'s latest stable release. It builds when the upstream release tag is missing or the shared base digest changes.
- **Manual Trigger**: Supports `workflow_dispatch` with options for `force_rebuild`, target `version`, or `build_proxy`.
- **Publishing**: Pushes images directly to GitHub Container Registry (`ghcr.io`), making them immediately available for `composectl update ai-comfyui` or `docker upgrade` on your host.
