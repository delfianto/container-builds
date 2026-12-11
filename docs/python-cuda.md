# Python CUDA

`ghcr.io/delfianto/python-cuda:13.5.1` is the shared Linux amd64 runtime for
ComfyUI and Fizgig. The release workflow also publishes it as `:latest`.

| Component | Version |
| --- | --- |
| Ubuntu | 26.04 LTS |
| NVIDIA CUDA base | 13.5.1 |
| CPython | 3.14.11 |
| PyTorch | 2.15.0+cu134 |
| TorchVision | 0.29.2+cu134 |
| TorchAudio | 2.11.1+cu134 |

The app builds use [the Torch constraints](../images/python-cuda/torch-constraints.txt) to keep the
CUDA-enabled wheels from the base. Compose deployments live in the
[Compose repository](https://github.com/delfianto/compose).

Build locally from the repository root with Docker.

```sh
docker build -t local/python-cuda:dev images/python-cuda
docker build --build-arg BASE_IMAGE=local/python-cuda:dev -t local/fizgig:dev images/fizgig
(cd images/comfyui && BASE_IMAGE=local/python-cuda:dev ./build.sh comfyui)
```
