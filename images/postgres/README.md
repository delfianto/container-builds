# postgres-docker

`ghcr.io/delfianto/postgres` bundles PostgreSQL 19, pgvector, and PGSTY VectorChord for Linux amd64. The image uses the standard PostgreSQL entrypoint and preloads `vchord`.

| Tag | Versions |
| --- | --- |
| `19` | Latest tested PostgreSQL 19 build |
| `19-<build>` | Exact build pin, using the GitHub Actions run number |
| `latest` | Alias for `19` |

A workflow rerun adds the attempt number to its exact tag, for example `19-42.2`. The image labels record the actual PostgreSQL, pgvector, and VectorChord versions.

## Run

The PostgreSQL entrypoint initializes a new cluster on the first start. Use `POSTGRES_PASSWORD_FILE` with a Docker secret or a read-only password file.

```sh
docker run -d --name postgres \
  --mount type=volume,source=postgres19,target=/var/lib/postgresql \
  --mount type=bind,source=/absolute/path/to/postgres_password,target=/run/secrets/postgres_password,readonly \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/postgres_password \
  -p 127.0.0.1:5432:5432 \
  ghcr.io/delfianto/postgres:19
```

Enable VectorChord in each database that uses it. `CASCADE` enables `vector` as well.

```sh
docker exec postgres psql -U postgres -d postgres -c 'CREATE EXTENSION vchord CASCADE;'
```

Mount persistent storage at `/var/lib/postgresql`. PostgreSQL 19 stores the cluster under `/var/lib/postgresql/19/docker`. For a rootless Docker bind mount, make sure the container's `postgres` user can traverse the mounted parent directory and write to the cluster directory. A PostgreSQL 18 cluster must be migrated to a separate PostgreSQL 19 directory. [PostgreSQL upgrade documentation](https://www.postgresql.org/docs/19/upgrading.html)

## Build

```sh
bash scripts/resolve-upstreams.sh > /tmp/postgres-upstreams.json
bash scripts/build-image.sh /tmp/postgres-upstreams.json postgres-vchord:dev
bash tests/smoke.sh postgres-vchord:dev
```

The resolver uses Docker Buildx, Git, an authenticated GitHub CLI, and jq. It pins the PostgreSQL 19 Bookworm amd64 image by digest, pgvector by commit, and the compatible PGSTY VectorChord package by SHA-256.

GitHub Actions checks those inputs every six hours and builds when they differ from the published `19` image. A push to `main` or manual run builds on demand. The workflow publishes only after the image starts PostgreSQL, verifies the installed versions, and executes an indexed vector search.

## Upstream source and licenses

The build files use the repository's MIT license. The image includes upstream software under its respective licenses. VectorChord's release package includes its copyright and license information. [PostgreSQL source](https://www.postgresql.org/ftp/source/) · [pgvector source](https://github.com/pgvector/pgvector) · [VectorChord releases](https://github.com/pgsty/vchord/releases)
