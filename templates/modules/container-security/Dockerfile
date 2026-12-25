# Pin base images by digest before production use:
#   docker buildx imagetools inspect docker.io/library/rockylinux:9
FROM docker.io/library/rockylinux:9 AS builder

RUN dnf -y install --setopt=install_weak_deps=False --allowerasing \
        gcc \
        make \
        pkgconf-pkg-config \
        curl \
        ca-certificates \
        binutils \
    && dnf clean all

ENV RUSTUP_HOME=/usr/local/rustup \
    CARGO_HOME=/usr/local/cargo \
    PATH=/usr/local/cargo/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \
    | sh -s -- -y --default-toolchain stable --profile minimal --no-modify-path

WORKDIR /build

COPY Cargo.toml Cargo.lock build.rs ./
# COPY crates ./crates
COPY src ./src

ARG {{APP_ENV_PREFIX}}_VERSION=""

RUN if [ -n "${{APP_ENV_PREFIX}}_VERSION" ]; then export {{APP_ENV_PREFIX}}_VERSION; else unset {{APP_ENV_PREFIX}}_VERSION; fi \
    && cargo build --release --locked \
    && strip /build/target/release/{{PROJECT_NAME}}


FROM docker.io/library/rockylinux:9-minimal

LABEL org.opencontainers.image.title="{{PROJECT_NAME}}" \
      org.opencontainers.image.description="{{DESCRIPTION}}" \
      org.opencontainers.image.source="{{REPO_URL}}" \
      org.opencontainers.image.licenses="{{LICENSE}}"

RUN microdnf -y upgrade --setopt=install_weak_deps=0 \
    && microdnf -y install --setopt=install_weak_deps=0 \
        ca-certificates \
        shadow-utils \
    && microdnf clean all \
    && rm -rf /var/cache/dnf /var/cache/yum \
    && groupadd --system --gid 10001 appuser \
    && useradd --system --uid 10001 --gid 10001 \
        --home-dir /var/lib/{{PROJECT_NAME}} \
        --create-home \
        --shell /sbin/nologin \
        appuser

COPY --from=builder /build/target/release/{{PROJECT_NAME}} /usr/local/bin/{{PROJECT_NAME}}
RUN chmod 0755 /usr/local/bin/{{PROJECT_NAME}}

USER 10001:10001
ENV HOME=/var/lib/{{PROJECT_NAME}} \
    RUST_LOG=info

ENTRYPOINT ["/usr/local/bin/{{PROJECT_NAME}}"]
