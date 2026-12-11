# Container builds

Custom Linux amd64 images for the homelab. This repository builds and publishes
images to GHCR. The [Compose repository](https://github.com/delfianto/compose)
contains the deployment definitions, mounts, and service configuration.

| Project | Published images | Compose project |
| --- | --- | --- |
| [ComfyUI](images/comfyui/) | `ghcr.io/delfianto/comfyui-app:latest`, `ghcr.io/delfianto/comfyui-proxy:latest`, and the [CUDA base](https://github.com/delfianto/container-builds/blob/main/images/comfyui/docker-bake.hcl) | [`ai/comfyui`](https://github.com/delfianto/compose/tree/main/ai/comfyui) |
| [Fizgig](images/fizgig/) | `ghcr.io/delfianto/fizgig:latest` | [`ai/fizgig`](https://github.com/delfianto/compose/tree/main/ai/fizgig) |
| [Ostris AI Toolkit](images/ai-toolkit/) | `ghcr.io/delfianto/ai-toolkit:latest` | [`ai/toolkit`](https://github.com/delfianto/compose/tree/main/ai/toolkit) |
| [PostgreSQL](images/postgres/) | `ghcr.io/delfianto/postgres:19` and `:latest` | [`db/postgres`](https://github.com/delfianto/compose/tree/main/db/postgres) |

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
Each image keeps its own tags, upstream versions, and dependency pins.

Publishing requires GHCR write access for this repository and the
corresponding repository variable set to `true`. Use `PUBLISH_COMFYUI`,
`PUBLISH_FIZGIG`, `PUBLISH_AI_TOOLKIT`, or `PUBLISH_POSTGRES`. Fizgig checks
the compressed image size before pushing. PostgreSQL runs database and vector
search smoke tests before pushing.

A new image is available to pull after a successful release. Service updates
are managed from the [Compose repository](https://github.com/delfianto/compose).

## Licenses

Each project directory includes its original license. Upstream applications
and bundled dependencies retain their own licenses.
