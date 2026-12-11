# Container builds

Custom Linux amd64 images for the homelab, published publicly on GHCR. The
[Compose repository](https://github.com/delfianto/compose) contains the
deployment definitions, mounts, and service configuration.

| Project | Published images | Compose project |
| --- | --- | --- |
| [ComfyUI](images/comfyui/) | `ghcr.io/delfianto/comfyui-app:latest`<br>`ghcr.io/delfianto/comfyui-proxy:latest` | [`ai/comfyui`](https://github.com/delfianto/compose/tree/main/ai/comfyui) |
| [Fizgig](images/fizgig/) | `ghcr.io/delfianto/fizgig:latest` | [`ai/fizgig`](https://github.com/delfianto/compose/tree/main/ai/fizgig) |
| [Ostris AI Toolkit](images/ai-toolkit/) | `ghcr.io/delfianto/ai-toolkit:latest` | [`ai/toolkit`](https://github.com/delfianto/compose/tree/main/ai/toolkit) |
| [PostgreSQL](images/postgres/) | `ghcr.io/delfianto/postgres:19` and `:latest` | [`db/postgres`](https://github.com/delfianto/compose/tree/main/db/postgres) |

ComfyUI and Fizgig share [`ghcr.io/delfianto/python-cuda:13.5.1`](docs/python-cuda.md),
also available as `:latest`. The base includes Ubuntu 26.04, NVIDIA CUDA
13.5.1, Python 3.14.11 and the stable PyTorch 2.15 CUDA 13.4 wheels.

## Build locally

Run commands from the repository root. Each project README covers its build
arguments, tests, and image-specific dependencies.

```sh
(cd images/comfyui && ./build.sh)
docker build -t local/fizgig:dev images/fizgig
docker build -t local/ai-toolkit:dev images/ai-toolkit
(cd images/postgres && bash scripts/resolve-upstreams.sh > /tmp/postgres-upstreams.json &&
  bash scripts/build-image.sh /tmp/postgres-upstreams.json local/postgres:dev)
```

## Releases

[GitHub Actions](https://github.com/delfianto/container-builds/actions) builds
each project on its own schedule. A change to a project's directory or
workflow can trigger that project's pipeline. Use the relevant workflow's
**Run workflow** button for pinned upstream builds and release options.
The **Python CUDA base** workflow publishes the shared base when its sources
change or when dispatched manually. Fizgig and ComfyUI check the base digest
when deciding whether to rebuild.

Publishing requires GHCR write access for this repository and the
corresponding repository variable set to `true`. Use `PUBLISH_COMFYUI`,
`PUBLISH_FIZGIG`, `PUBLISH_AI_TOOLKIT`, or `PUBLISH_POSTGRES`. Fizgig checks
the compressed image size before applying release tags. PostgreSQL runs database
and vector search smoke tests before pushing.

A new image is available to pull after a successful release. Service updates
are managed from the [Compose repository](https://github.com/delfianto/compose).

## Licenses

Each project directory includes its original license. Upstream applications
and bundled dependencies retain their own licenses.
