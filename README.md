# poneyh-toolbox

Setup and deploy a ready-to-use LLVM toolchain (Clang, lld, libc++) across machines,
with a single command.

---

## What it does

`poneyh-toolbox` is a personal toolchain manager. It fetches the latest
[llvm-mingw](https://github.com/mstorsjo/llvm-mingw) release, runs a smoke test
against it, and installs it only if the test passes — keeping any previously working
toolchain intact on failure.

```text
deploy = download → smoke test → install
```

The smoke test compiles and runs a C++23 hello-world using `-stdlib=libc++` and
`-fuse-ld=lld`, confirming the full LLVM stack is functional before anything gets
deployed.

---

## Usage

**Requirements:** Python 3.14+, [uv](https://github.com/astral-sh/uv), CMake 3.20+,
Ninja, curl, unzip

```sh
uv sync

# Download latest llvm-mingw, test it, install to C:/tools/llvm
uv run main.py deploy

# Smoke-test the currently installed toolchain
uv run main.py test
```

---

## Toolchain

| Component | Choice |
| --- | --- |
| Compiler | Clang 20+ |
| Linker | lld |
| C++ stdlib | libc++ |
| Build system | CMake + Ninja |
| Standard | C++23 |

---

## Platform support

| Platform | Architecture | Status |
| --- | --- | --- |
| Windows | x86_64 | Working |
| Linux | x86_64 | Planned |
| macOS | x86_64 / arm64 | Planned |

---

## Install location

| Platform | Path |
| --- | --- |
| Windows | `C:/tools/llvm` |

---

## Credits

Prebuilt binaries provided by
[mstorsjo/llvm-mingw](https://github.com/mstorsjo/llvm-mingw), distributed under
the **Apache 2.0 License with LLVM exception**. License included in every release
archive.

Built on [LLVM](https://llvm.org) — all credits to the LLVM Team and contributors.

---

Maintained by **Seb Paoli** ([@poneyh](https://github.com/poneyh-org)) — Apache 2.0

![Static Badge](https://img.shields.io/badge/Built_with_Love-bb68ff) — Poneyh to the people
