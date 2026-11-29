#!/usr/bin/env bash
set -euo pipefail

lock=${1:?Usage: bash scripts/build-image.sh LOCK IMAGE}
image=${2:?Usage: bash scripts/build-image.sh LOCK IMAGE}
read_lock() { jq -er "$1" "$lock"; }

docker build --platform linux/amd64 \
  --build-arg "BASE_IMAGE=$(read_lock .base)" \
  --build-arg "PGVECTOR_COMMIT=$(read_lock .pgvector.commit)" \
  --build-arg "VCHORD_URL=$(read_lock .vchord.url)" \
  --build-arg "VCHORD_CHECKSUM=$(read_lock .vchord.digest)" \
  --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" \
  --label "org.opencontainers.image.version=$(read_lock .postgres)" \
  --label "io.github.delfianto.postgres.pgvector=$(read_lock .pgvector.version)" \
  --label "io.github.delfianto.postgres.vchord=$(read_lock .vchord.version)" \
  --label "io.github.delfianto.postgres.upstream=$(sha256sum < "$lock" | cut -d ' ' -f1)" \
  --tag "$image" .
