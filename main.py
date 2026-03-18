#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Script to build LLVM runtimes with LLVM toolchain."""

import argparse
import os
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).parent
SRC_DIR = ROOT / "src"
BUILD_DIR = SRC_DIR / "build"
RUNTIMES_BUILD_DIR = SRC_DIR / "build-runtimes"
INSTALL_DIR = ROOT / "install"
TOOLCHAIN_DIR = ROOT / "toolchain"

RUNTIMES = "libcxx;libcxxabi;libunwind;compiler-rt"

LLVM_REPO = "https://github.com/llvm/llvm-project.git"
LLVM_RELEASE_URL = "https://github.com/llvm/llvm-project/releases/download"


def download_toolchain(tag: str) -> pathlib.Path:
    """Download and extract a prebuilt LLVM toolchain for Linux x86_64.

    Args:
        tag (str): LLVM tag (e.g. llvmorg-19.1.7)

    Returns:
        pathlib.Path: path to the extracted toolchain directory

    """
    version = tag.removeprefix("llvmorg-")
    archive_name = f"LLVM-{version}-Linux-X64.tar.xz"
    url = f"{LLVM_RELEASE_URL}/{tag}/{archive_name}"
    dest = TOOLCHAIN_DIR / archive_name
    toolchain_path = TOOLCHAIN_DIR / archive_name.removesuffix(".tar.xz")

    if toolchain_path.exists():
        print(f"[toolchain] Already downloaded: {toolchain_path}")
        return toolchain_path

    TOOLCHAIN_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[toolchain] Downloading {url} ...")
    subprocess.run(
        ["curl", "-L", "--progress-bar", "-o", str(dest), url],
        check=True,
    )
    print(f"[toolchain] Extracting {archive_name} ...")
    subprocess.run(
        ["tar", "-xf", str(dest), "-C", str(TOOLCHAIN_DIR)],
        check=True,
    )
    dest.unlink()
    return toolchain_path


def checkout(tag: str) -> None:
    """Clone llvm-project at the given tag into src/.

    Args:
        tag (str): LLVM tag to checkout (e.g. llvmorg-19.1.7)

    """
    if SRC_DIR.exists():
        print("[checkout] src/ already exists — skipping clone")
        return
    print(f"[checkout] Cloning llvm-project @ {tag} ...")
    subprocess.run(
        [
            "git",
            "clone",
            "--depth",
            "1",
            "--branch",
            tag,
            LLVM_REPO,
            str(SRC_DIR),
        ],
        check=True,
    )


def toolchain_env(toolchain: pathlib.Path) -> dict:
    """Build an env dict that prioritizes the given toolchain over the system.

    Args:
        toolchain (pathlib.Path): path to the prebuilt LLVM toolchain directory

    Returns:
        dict: environment variables with toolchain paths prepended

    """
    env = os.environ.copy()
    env["PATH"] = f"{toolchain}/bin:{env.get('PATH', '')}"
    env["LD_LIBRARY_PATH"] = (
        f"{toolchain}/lib:{env.get('LD_LIBRARY_PATH', '')}"
    )
    env["CMAKE_PREFIX_PATH"] = (
        f"{toolchain}/lib/cmake:{env.get('CMAKE_PREFIX_PATH', '')}"
    )
    return env


def configure_runtimes(toolchain: pathlib.Path) -> None:
    """Configure the build of LLVM runtimes using the given toolchain.

    Args:
        toolchain (pathlib.Path): path to the prebuilt LLVM toolchain directory

    """
    RUNTIMES_BUILD_DIR.mkdir(parents=True, exist_ok=True)
    INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    env = toolchain_env(toolchain)
    print("[configure-runtimes] Running cmake ...")
    subprocess.run(
        [
            "cmake",
            "-B",
            str(RUNTIMES_BUILD_DIR),
            "-S",
            str(SRC_DIR / "runtimes"),
            "-G",
            "Ninja",
            "-DCMAKE_BUILD_TYPE=RelWithDebInfo",
            f"-DCMAKE_C_COMPILER={toolchain}/bin/clang",
            f"-DCMAKE_CXX_COMPILER={toolchain}/bin/clang++",
            "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON",
            "-DLLVM_USE_LINKER=mold",
            "-DLLVM_INCLUDE_TESTS=OFF",
            "-DLIBCXX_USE_COMPILER_RT=ON",
            "-DLIBCXXABI_USE_COMPILER_RT=ON",
            "-DLIBCXXABI_USE_LLVM_UNWINDER=ON",
            f"-DLLVM_ENABLE_RUNTIMES={RUNTIMES}",
            f"-DCMAKE_INSTALL_PREFIX={INSTALL_DIR}",
        ],
        env=env,
        check=True,
    )


def build(build_dir: pathlib.Path, env: dict | None = None) -> None:
    """Run cmake build.

    Args:
        build_dir (pathlib.Path): cmake build directory
        env (dict | None): optional environment override

    """
    print("[build] Running build ...")
    subprocess.run(
        ["cmake", "--build", ".", "--parallel"],
        cwd=build_dir,
        env=env,
        check=True,
    )


def install(build_dir: pathlib.Path) -> None:
    """Run cmake install.

    Args:
        build_dir (pathlib.Path): cmake build directory

    """
    print("[install] Running install ...")
    subprocess.run(
        ["cmake", "--install", "."],
        cwd=build_dir,
        check=True,
    )


def main() -> None:
    """Run LLVM runtimes build workflow."""
    parser = argparse.ArgumentParser(
        description="Build LLVM runtimes (libcxx, libcxxabi, libunwind, compiler-rt)"
    )
    parser.add_argument(
        "tag", help="LLVM tag to checkout (e.g. llvmorg-19.1.7)"
    )
    args = parser.parse_args()

    checkout(args.tag)
    toolchain = download_toolchain(args.tag)
    env = toolchain_env(toolchain)
    configure_runtimes(toolchain)
    build(RUNTIMES_BUILD_DIR, env)
    install(RUNTIMES_BUILD_DIR)


if __name__ == "__main__":
    main()
