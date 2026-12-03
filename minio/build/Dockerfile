FROM golang:1.24-bookworm AS build

ENV CGO_ENABLED=0 \
    GOBIN=/out \
    GOMAXPROCS=2 \
    GOFLAGS="-p=2"

RUN go install github.com/minio/minio@RELEASE.2025-04-22T22-12-26Z
RUN go install github.com/minio/mc@RELEASE.2025-04-16T18-13-26Z

FROM debian:bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl \
 && rm -rf /var/lib/apt/lists/*

COPY --from=build /out/minio /usr/local/bin/minio
COPY --from=build /out/mc /usr/local/bin/mc

ENTRYPOINT ["/usr/local/bin/minio"]
