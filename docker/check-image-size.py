"""Enforce a compressed layer size budget on an OCI image layout."""

import argparse
import json
from pathlib import Path


def read_blob(layout: Path, descriptor: dict) -> dict:
    algorithm, digest = descriptor["digest"].split(":", 1)
    return json.loads((layout / "blobs" / algorithm / digest).read_text())


def amd64_size(layout: Path) -> int:
    index = json.loads((layout / "index.json").read_text())
    (descriptor,) = index["manifests"]
    manifest = read_blob(layout, descriptor)
    if "manifests" in manifest:
        (descriptor,) = (
            child
            for child in manifest["manifests"]
            if child.get("platform", {}).get("os") == "linux"
            and child["platform"].get("architecture") == "amd64"
        )
        manifest = read_blob(layout, descriptor)
    config = read_blob(layout, manifest["config"])
    if (config["os"], config["architecture"]) != ("linux", "amd64"):
        raise ValueError("Expected a Linux amd64 image")
    return sum(layer["size"] for layer in manifest["layers"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path)
    parser.add_argument("limit_bytes", type=int)
    args = parser.parse_args()
    size = amd64_size(args.layout)
    result = f"Compressed Linux amd64 layers are {size / 1e9:.2f} GB (limit {args.limit_bytes / 1e9:.2f} GB)"
    print(result)
    if size > args.limit_bytes:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
