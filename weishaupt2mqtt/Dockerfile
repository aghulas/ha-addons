ARG BUILD_FROM=python:3.11-slim-bookworm
FROM ${BUILD_FROM}
# The add-on's version, which the Supervisor passes to the build: named in the installation report's experimental reads
ARG BUILD_VERSION=""

ENV LANG=C.UTF-8 \
    WEISHAUPT_ADDON_VERSION=${BUILD_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      jq \
      netcat-openbsd \
 && rm -rf /var/lib/apt/lists/*

# Pinned ebusd binary (aghulas/ebusd) verified by SHA-256
ARG TARGETARCH
ARG EBUSD_RELEASE=v26.1-weishaupt.3
ARG EBUSD_SHA256_aarch64=4b1ccf51dabfa22f1859137720de5c6b8addc670f903e8c9ad8dafecad7db800
ARG EBUSD_SHA256_amd64=7c66cd9b0eedad1c32d760f01c9d8f9db4b141f0b5ce68d3bef0b7bdac154f73
RUN set -e; \
    case "${TARGETARCH:-$(dpkg --print-architecture)}" in \
      arm64|aarch64) arch="aarch64"; sha="${EBUSD_SHA256_aarch64}" ;; \
      amd64|x86_64)  arch="amd64";   sha="${EBUSD_SHA256_amd64}" ;; \
      *) echo "Unsupported architecture: ${TARGETARCH}"; exit 1 ;; \
    esac; \
    curl -fsSL -o /usr/bin/ebusd \
      "https://github.com/aghulas/ebusd/releases/download/${EBUSD_RELEASE}/ebusd-${arch}"; \
    echo "${sha}  /usr/bin/ebusd" | sha256sum -c -; \
    chmod 755 /usr/bin/ebusd

# Pinned Weishaupt CSV definitions verified by SHA-256
ARG DEFS_VERSION=4.10.1
ARG DEFS_SHA256=b654d35fe825ae43fcccc5c31c6225af14cd42bb09ba77e3d2a4640ad06fa165
RUN set -e; \
    mkdir -p /etc/weishaupt/config; \
    curl -fsSL -o /tmp/defs.tar.gz \
      "https://github.com/aghulas/ebusd-configuration/releases/download/weishaupt-${DEFS_VERSION}/weishaupt-ebusd-config-${DEFS_VERSION}.tar.gz"; \
    echo "${DEFS_SHA256}  /tmp/defs.tar.gz" | sha256sum -c -; \
    tar xzf /tmp/defs.tar.gz -C /etc/weishaupt/config --strip-components=1; \
    rm -f /tmp/defs.tar.gz

WORKDIR /app
COPY pyproject.toml README.md /app/
COPY src /app/src
COPY data /app/data
# The metadata file must be the one of the definitions release (weishaupt-metadata-<version>.json, checked by SHA-256);
# a mismatch of versions stops the build rather than the bridge.
ARG DEFS_METADATA_SHA256=3d6042720711d38b1bdf3fafce7f8a2cf146e59946b089d9c9bb835f20e27e7d
RUN set -e; \
    mkdir -p /etc/weishaupt; \
    curl -fsSL -o /tmp/metadata.json \
      "https://github.com/aghulas/ebusd-configuration/releases/download/weishaupt-${DEFS_VERSION}/weishaupt-metadata-${DEFS_VERSION}.json"; \
    echo "${DEFS_METADATA_SHA256}  /tmp/metadata.json" | sha256sum -c -; \
    mv /tmp/metadata.json /etc/weishaupt/metadata.json; \
    have="$(jq -r '.definitions.version' /etc/weishaupt/metadata.json)"; \
    if [ "${have}" != "${DEFS_VERSION}" ]; then \
      echo "ERROR: metadata is for definitions ${have}, DEFS_VERSION is ${DEFS_VERSION}" >&2; exit 1; \
    fi
# Optional: a pre-release of the definitions (a GitHub pre-release, version like 4.0.0-rc.1), bundled beside the
# stable set in /etc/weishaupt/preview and run only with the option definitions_preview. Empty: none bundled (the
# option then does nothing and says so). Updating the bundled pre-release is these three ARGs and a rebuild, as
# for the stable set; the same checks apply (SHA-256 of both files, the metadata's version).
ARG DEFS_PREVIEW_VERSION=
ARG DEFS_PREVIEW_SHA256=
ARG DEFS_PREVIEW_METADATA_SHA256=
RUN set -e; \
    if [ -z "${DEFS_PREVIEW_VERSION}" ]; then exit 0; fi; \
    case "${DEFS_PREVIEW_VERSION}" in *-rc.*) ;; *) echo "ERROR: DEFS_PREVIEW_VERSION ${DEFS_PREVIEW_VERSION} is not a pre-release (-rc.N)" >&2; exit 1;; esac; \
    mkdir -p /etc/weishaupt/preview/config; \
    base="https://github.com/aghulas/ebusd-configuration/releases/download/weishaupt-${DEFS_PREVIEW_VERSION}"; \
    curl -fsSL -o /tmp/defs.tar.gz "${base}/weishaupt-ebusd-config-${DEFS_PREVIEW_VERSION}.tar.gz"; \
    echo "${DEFS_PREVIEW_SHA256}  /tmp/defs.tar.gz" | sha256sum -c -; \
    tar xzf /tmp/defs.tar.gz -C /etc/weishaupt/preview/config --strip-components=1; \
    rm -f /tmp/defs.tar.gz; \
    curl -fsSL -o /tmp/metadata.json "${base}/weishaupt-metadata-${DEFS_PREVIEW_VERSION}.json"; \
    echo "${DEFS_PREVIEW_METADATA_SHA256}  /tmp/metadata.json" | sha256sum -c -; \
    mv /tmp/metadata.json /etc/weishaupt/preview/metadata.json; \
    have="$(jq -r '.definitions.version' /etc/weishaupt/preview/metadata.json)"; \
    if [ "${have}" != "${DEFS_PREVIEW_VERSION}" ]; then \
      echo "ERROR: preview metadata is for definitions ${have}, DEFS_PREVIEW_VERSION is ${DEFS_PREVIEW_VERSION}" >&2; exit 1; \
    fi
RUN pip install --no-cache-dir .

COPY docker/run.sh /run.sh
COPY docker/healthcheck.sh /healthcheck.sh
RUN chmod +x /run.sh /healthcheck.sh

# Healthy while starting (up to about two minutes: ebusd's port, its first scan, the scan of scan_addresses) and
# while the bundled ebusd answers on its loopback port; never tied to the bus signal. See docker/healthcheck.sh.
HEALTHCHECK --interval=60s --timeout=15s --start-period=180s --retries=3 CMD ["/healthcheck.sh"]

ENTRYPOINT ["/run.sh"]
