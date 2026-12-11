# syntax=docker/dockerfile:1

ARG BASE_IMAGE=postgres:19-bookworm

FROM ${BASE_IMAGE} AS pgvector
ARG PGVECTOR_COMMIT
ADD https://github.com/pgvector/pgvector.git#${PGVECTOR_COMMIT} /src/pgvector
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential "postgresql-server-dev-${PG_MAJOR}=${PG_VERSION}" \
    && make -C /src/pgvector OPTFLAGS="" \
    && make -C /src/pgvector DESTDIR=/extensions install \
    && install -Dm644 /src/pgvector/LICENSE /extensions/usr/share/doc/pgvector/LICENSE

FROM ${BASE_IMAGE} AS vchord
ARG VCHORD_URL
ARG VCHORD_CHECKSUM
ADD --checksum=${VCHORD_CHECKSUM} ${VCHORD_URL} /tmp/vchord.deb
RUN dpkg-deb --extract /tmp/vchord.deb /extensions

FROM ${BASE_IMAGE}
COPY --from=pgvector /extensions/ /
COPY --from=vchord /extensions/ /

LABEL org.opencontainers.image.source="https://github.com/delfianto/container-builds" \
      org.opencontainers.image.description="PostgreSQL 19 with pgvector and PGSTY VectorChord"

CMD ["postgres", "-c", "shared_preload_libraries=vchord"]
