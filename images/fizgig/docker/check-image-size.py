"""Enforce a compressed layer size budget on an OCI layout or registry image."""

import argparse
import json
import subprocess
from pathlib import Path


def read_blob(layout: Path, descriptor: dict) -> dict:
    algorithm, digest = descriptor["digest"].split(":", 1)
    return json.loads((layout / "blobs" / algorithm / digest).read_text())


def amd64_descriptor(index: dict) -> dict:
    (descriptor,) = (
        child
        for child in index["manifests"]
        if child.get("platform", {}).get("os") == "linux"
        and child["platform"].get("architecture") == "amd64"
    )
    return descriptor


def compressed_size(manifest: dict, config: dict) -> int:
    if (config["os"], config["architecture"]) != ("linux", "amd64"):
        raise ValueError("Expected a Linux amd64 image")
    return sum(layer["size"] for layer in manifest["layers"])


def amd64_size(layout: Path) -> int:
    index = json.loads((layout / "index.json").read_text())
    (descriptor,) = index["manifests"]
    manifest = read_blob(layout, descriptor)
    if "manifests" in manifest:
        manifest = read_blob(layout, amd64_descriptor(manifest))
    return compressed_size(manifest, read_blob(layout, manifest["config"]))


def inspect_registry(image: str, *options: str) -> dict:
    return json.loads(
        subprocess.check_output(["docker", "buildx", "imagetools", "inspect", *options, image])
    )


def registry_size(image: str) -> int:
    manifest = inspect_registry(image, "--raw")
    if "manifests" in manifest:
        repository, _, _ = image.rpartition("@")
        image = f"{repository}@{amd64_descriptor(manifest)['digest']}"
        manifest = inspect_registry(image, "--raw")
    return compressed_size(manifest, inspect_registry(image, "--format", "{{json .Image}}"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", help="OCI layout path or registry image pinned by digest")
    parser.add_argument("limit_bytes", type=int)
    parser.add_argument("--registry", action="store_true")
    args = parser.parse_args()
    if args.registry and "@" not in args.image:
        parser.error("--registry requires an image pinned by digest")
    size = registry_size(args.image) if args.registry else amd64_size(Path(args.image))
    result = f"Compressed Linux amd64 layers are {size / 1e9:.2f} GB (limit {args.limit_bytes / 1e9:.2f} GB)"
    print(result)
    if size > args.limit_bytes:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
