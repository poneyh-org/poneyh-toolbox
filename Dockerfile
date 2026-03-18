FROM alpine:3.21

# gcompat + libgcc + libstdc++ allow running the glibc-compiled LLVM prebuilt
# toolchain (LLVM-*.tar.xz from GitHub releases) on Alpine/musl.
# gcompat is a glibc compatibility shim on top of musl, originally by Adélie Linux:
#   https://git.adelielinux.org/adelie/gcompat
# libstdc++ is the C++ runtime only — GCC compiler is NOT installed.
# musl-dev + linux-headers provide system headers for the runtimes build.
RUN apk add --no-cache \
    ca-certificates \
    cmake \
    curl \
    git \
    gcompat \
    libgcc \
    libstdc++ \
    linux-headers \
    mold \
    musl-dev \
    ninja \
    python3 \
    tar \
    xz

# uv — musl-compatible binary from the official image (deterministic, no curl at build time)
# https://docs.astral.sh/uv/guides/integration/docker/#installing-uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# uv will download CPython 3.14 musl build on first invocation
# https://docs.astral.sh/uv/reference/settings/#python-downloads
ENV UV_PYTHON_DOWNLOADS=automatic

WORKDIR /workspace
