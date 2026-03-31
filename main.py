#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Script to build LLVM runtimes with LLVM toolchain."""

import argparse
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent

IS_WINDOWS = sys.platform == "win32"
IS_LINUX = sys.platform.startswith("linux")


def download_llvm_mingw() -> pathlib.Path:
    """Download and extract the latest llvm-mingw release to a tmp directory.

    Returns:
        pathlib.Path: path to the extracted toolchain directory.

    """
    if not IS_WINDOWS:
        print(f"[download] Unsupported platform: {sys.platform}")
        sys.exit(1)

    mingw_llvm_repo = "https://github.com/mstorsjo/llvm-mingw"
    result = subprocess.run(
        [
            "git",
            "ls-remote",
            "--tags",
            "--refs",
            "--sort=-v:refname",
            mingw_llvm_repo,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    # The first tag listed is "nightly" so get the second one.
    latest_tag = result.stdout.splitlines()[1]
    # tags are in the format ${commit_hash}\trefs/tags/${tag_name}
    latest_tag = latest_tag.split("/")[-1]
    print(f"[download] Latest tag from {mingw_llvm_repo}: {latest_tag}")

    tmp_dir = ROOT / "tmp"
    if tmp_dir.exists():
        print(f"[download] Cleaning previous tmp directory at {tmp_dir} ...")
        subprocess.run(["rm", "-rf", tmp_dir.as_posix()], check=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    archive_name = f"llvm-mingw-{latest_tag}-ucrt-x86_64.zip"
    package_url = (
        f"{mingw_llvm_repo}/releases/download/{latest_tag}/{archive_name}"
    )
    dest = tmp_dir / archive_name
    print(f"[download] Downloading {package_url} ...")
    subprocess.run(
        ["curl", "-L", "--progress-bar", "-o", dest.as_posix(), package_url],
        check=True,
    )

    print(f"[download] Extracting {dest} ...")
    subprocess.run(
        ["unzip", dest.as_posix(), "-d", tmp_dir.as_posix()],
        check=True,
    )
    dest.unlink()

    return tmp_dir / f"llvm-mingw-{latest_tag}-ucrt-x86_64"


def install_toolchain(extracted_dir: pathlib.Path) -> None:
    """Move an extracted toolchain to C:/tools/llvm.

    Args:
        extracted_dir: Path to the extracted toolchain directory.

    """
    target_dir = pathlib.Path("C:/tools/llvm")
    if target_dir.exists():
        print(f"[install] Cleaning previous toolchain at {target_dir} ...")
        subprocess.run(["rm", "-rf", target_dir.as_posix()], check=True)
    target_dir.parent.mkdir(parents=True, exist_ok=True)
    print(f"[install] Moving {extracted_dir} to {target_dir} ...")
    subprocess.run(
        ["mv", extracted_dir.as_posix(), target_dir.as_posix()],
        check=True,
    )


def cmd_deploy() -> None:
    """Download, smoke-test, then install the latest llvm-mingw toolchain."""
    extracted_dir = download_llvm_mingw()

    print("[deploy] Running smoke test on extracted toolchain ...")
    if run_test(toolchain_path=extracted_dir) != 0:
        print("[deploy] Smoke test failed — aborting deploy.")
        sys.exit(1)

    install_toolchain(extracted_dir)


TEST_HELLO_DIR = ROOT / "test" / "hello"
TEST_BUILD_DIR = ROOT / "test" / "build"


def run_test(toolchain_path: pathlib.Path | None = None) -> int:
    """Build and run the hello-world smoke test.

    Args:
        toolchain_path: Path to the toolchain bin directory parent. If None,
            uses whatever clang/clang++ is in PATH.

    Returns:
        int: exit code (0 on success)

    """
    if TEST_BUILD_DIR.exists():
        print(f"[test] Cleaning previous build at {TEST_BUILD_DIR} ...")
        subprocess.run(["rm", "-rf", TEST_BUILD_DIR.as_posix()], check=True)
    TEST_BUILD_DIR.mkdir(parents=True, exist_ok=True)

    ext = ".exe" if IS_WINDOWS else ""
    cmake_args = [
        "cmake",
        "-B",
        TEST_BUILD_DIR.as_posix(),
        "-S",
        TEST_HELLO_DIR.as_posix(),
        "-G",
        "Ninja",
        "-DCMAKE_BUILD_TYPE=Release",
    ]
    if toolchain_path is not None:
        bin_dir = toolchain_path / "bin"
        cmake_args += [
            f"-DCMAKE_CXX_COMPILER={bin_dir / ('clang++' + ext)}",
        ]

    print("[test] Configuring hello-world ...")
    subprocess.run(cmake_args, check=True)

    print("[test] Building hello-world ...")
    subprocess.run(
        ["cmake", "--build", ".", "--parallel"],
        cwd=TEST_BUILD_DIR,
        check=True,
    )

    binary = TEST_BUILD_DIR / ("hello.exe" if IS_WINDOWS else "hello")
    print(f"[test] Running {binary} ...")
    result = subprocess.run([binary.as_posix()])

    if result.returncode == 0:
        print("[test] OK — toolchain smoke test passed.")
    else:
        print(f"[test] FAILED — exit code {result.returncode}")
    return result.returncode


def main() -> None:
    """Entry point — dispatch subcommands."""
    parser = argparse.ArgumentParser(
        description="poneyh-toolbox — build and test a 100% LLVM toolchain"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("deploy", help="Deploy LLVM binaries depending on platform")

    sub.add_parser(
        "test", help="Smoke-test a built toolchain with a hello-world binary"
    )

    args = parser.parse_args()
    if args.command == "deploy":
        cmd_deploy()
    elif args.command == "test":
        sys.exit(run_test())


if __name__ == "__main__":
    main()
