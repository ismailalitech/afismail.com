+++
title = "memviz: where each C variable lives in memory"
description = "A free command-line tool for Arm Cortex-M. It reads the real compiler output and draws an animated map of Flash and RAM, one declaration at a time. Download, examples and how it works."
weight = 80

[params]
  topics = ["Tool"]
  toc = true
+++

memviz answers one question: **where does each C variable live?** Give it a C file, or a linked `.elf`, for an
Arm Cortex-M part. It reads the symbol table and the debug information the compiler wrote, and produces an animated page.
The C code is on the left, the memory map on the right, and each declaration flies from its source line into the
block where the compiler really put it.

![A frame from the memviz animation: source lines on the left, Flash and RAM blocks on the right](/memviz/preview.png)

**[Open the live example](/memviz/example.html)** ·
**[Compare gcc and clang on the same file](/memviz/compare-gcc-vs-clang.html)**

Everything shown comes from the binary. The few things a binary cannot tell, string literals matched by content and
`malloc` sizes, are marked *inferred*. memviz never guesses a location: if the compiler removed a variable, the page
shows it as *optimised away*.

## Download

Version 0.1.0, MIT licence. The tool is Python (3.9 or newer) and needs an Arm compiler on your path:
`arm-none-eabi-gcc` (preferred) or `clang`. Arm Compiler 6 and IAR are used if they are installed.

| File | What it is |
|---|---|
| [memviz-0.1.0-py3-none-any.whl](/memviz/downloads/memviz-0.1.0-py3-none-any.whl) | The installable package |
| [memviz-0.1.0-source.zip](/memviz/downloads/memviz-0.1.0-source.zip) | Source, tests, examples and the documentation |
| [SHA256SUMS.txt](/memviz/downloads/SHA256SUMS.txt) | Checksums of both files |

```sh
pip install memviz-0.1.0-py3-none-any.whl
memviz --list-compilers
memviz example.c            # writes memviz.html: open it in a browser
```

The same files, with the full source history, are on the project page at
[github.com/ismailalitech/memviz](https://github.com/ismailalitech/memviz) under Releases.
The example file used on this page is [example.c](/memviz/example.c). To check a download, run
`sha256sum -c SHA256SUMS.txt` in the folder that holds the files.

Exporting a GIF or an MP4 needs the optional extra (`pip install "memviz[video]"`, which installs Playwright
with Chrome or Chromium) and `ffmpeg`.

## Using it

```sh
memviz main.c --cpu cortex-m33 --opt O2 --gif out.gif --mp4 out.mp4
memviz main.c --json model.json                                # only the placement data
memviz --elf build/app.elf --map build/app.map --src-root .    # a real linked build
memviz main.c --compare gcc,clang --json diff.json             # what differs between compilers
```

- **Compile mode** compiles each file for the chosen core and optimisation level (default Cortex-M4, `-O0`) and reads
  the object files.
- **ELF mode** reads a linked image: real addresses, section sizes and the `.data` load address. Flash and RAM use is
  computed the same way as `arm-none-eabi-size` does.
- **Compare mode** analyses the same file with several compilers and lists every declaration whose section, region,
  size or location differs.

## How the placements are found

| Kind | How memviz decides |
|---|---|
| Globals and statics | The debug entry for the variable, followed through its relocation to the symbol and its section. In an ELF, the address is mapped to its section |
| Functions | The debug entry with code, the size from the symbol table |
| Locals and parameters | Frame offset gives the stack, a register location gives a register, a location list gives "register or stack, changes during the function", no location gives optimised away. Parameters also show the Arm calling-convention register they arrive in |
| String literals | Listed by clang in the debug data. Otherwise found by searching the read-only sections for the bytes, and marked *inferred* |
| Heap | `malloc`, `calloc` and `pvPortMalloc` sizes found in the source, marked *inferred* |

The JSON model that drives the page is documented in the source zip (`docs/MODEL.md`).

## How far it was checked

- **On the host:** the test suite compiles its fixtures with gcc and clang for Cortex-M0, M4 and M33 at `-O0`, `-O2` and
  `-Os`, and checks every placement against `objdump -t`. 122 tests pass. Compilers that are not installed (Arm
  Compiler 6, IAR) are reported as skipped, not as passed.
- **On a real board:** `memviz verify` builds a small firmware, flashes only the range it needs after backing it up,
  reads memory through the debug probe and compares it with the model. On an STM32H573I-DK it passed 23 of 23 checks on the
  placement fixture and 18 of 18 on the example above. The flash backup was restored byte for byte afterwards.
  Locals that live only in registers, and `.noinit` values, are reported as skipped.
- `memviz verify` only uses reversible actions. It never writes option bytes, read-out protection, TrustZone, OTP or
  lock bits, and it refuses to run on an STM32H5 with TrustZone enabled.

## Limits

- **Arm Cortex-M only.** Parts that are not Arm, such as 8-bit AVR or MSP430, are not supported.
- Locals are shown where the debug information says they live. At `-O2` many are in registers or optimised away, and
  the page says so.
- String literals and heap blocks are inferred, not read from the binary.
- There is no PyPI release yet: install from the file above.
- This is version 0.1.0. Bug reports and sample files that show a wrong placement are welcome.
