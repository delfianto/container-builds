#!/usr/bin/env bash
set -euo pipefail

base=postgres:19-bookworm
digest=$(docker buildx imagetools inspect --raw "$base" | jq -er '
  .manifests[] | select(.platform.os == "linux" and .platform.architecture == "amd64") | .digest')
[[ "$digest" =~ ^sha256:[0-9a-f]{64}$ ]]
base="$base@$digest"
postgres_version=$(docker buildx imagetools inspect --format '{{json .Image}}' "$base" | jq -er '
  .config.Env[] | select(startswith("PG_VERSION=")) | capture("^PG_VERSION=(?<version>19\\.[0-9]+)-").version')

pgvector_ref=$(git ls-remote --tags --refs https://github.com/pgvector/pgvector.git |
  awk '$2 ~ /^refs\/tags\/v[0-9]+\.[0-9]+\.[0-9]+$/ { sub("refs/tags/v", "", $2); print $2, $1 }' |
  sort -Vk1,1 | tail -n1)
read -r pgvector_version tag_object <<< "$pgvector_ref"
pgvector_commit=$(git ls-remote --tags https://github.com/pgvector/pgvector.git \
  "refs/tags/v${pgvector_version}^{}" | cut -f1)
pgvector_commit=${pgvector_commit:-$tag_object}
[[ "$pgvector_commit" =~ ^[0-9a-f]{40}$ ]]

# Select the newest stable release with a published package for this platform.
asset=$(gh api --paginate 'repos/pgsty/vchord/releases?per_page=100' | jq -ecs '
  add | map(select(.draft == false and .prerelease == false and
    (.tag_name | test("^[0-9]+\\.[0-9]+\\.[0-9]+$"))))
  | sort_by(.tag_name | split(".") | map(tonumber)) | reverse
  | first(.[] as $release | $release.assets[]
    | select(.name | test("^postgresql-19-vchord_[0-9.]+-[0-9]+_amd64\\.deb$"))
    | {version: $release.tag_name, url: .browser_download_url, digest: .digest})')
jq -e '.digest | test("^sha256:[0-9a-f]{64}$")' <<< "$asset" >/dev/null

jq -nS --arg base "$base" --arg postgres "$postgres_version" \
  --arg pgvector "$pgvector_version" --arg pgvector_commit "$pgvector_commit" --argjson vchord "$asset" \
  '{base: $base, postgres: $postgres, pgvector: {version: $pgvector, commit: $pgvector_commit}, vchord: $vchord}'
