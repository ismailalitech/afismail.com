+++
title = "memviz: where each C variable lives on a Cortex-M"
description = "A command-line tool that compiles a C file for an Arm Cortex-M, reads the symbol table and the DWARF debug information, and draws each declaration in the memory block where the compiler put it."
date = '2026-12-12T09:00:00+01:00'
draft = false
weight = 30

[params]
  project = true
  platform = "Arm Cortex-M0, M4 and M33"
  status = "Version 0.3.0 on GitHub: visualiser, board check, CI size gate; presence and tz are experimental"
  problem = "Where a C declaration ends up (Flash, RAM, stack, a register, or nowhere) is usually explained with a hand-drawn picture. The picture is rarely checked against what a compiler did with the code in front of you."
  role = "Designed and built it: the ELF and DWARF reader, the placement model, the renderer, the compiler comparison and the check on a real board."
  result = "An animated memory map in which every placement comes from the binary. On an STM32H573I-DK the placements of two test programs were read back through the debug probe: 23 of 23 and 18 of 18 checks passed, and the flash that was programmed was restored byte for byte."
  hardware = "STM32H573I-DK with ST-LINK V3 for the check on hardware, and a built-in Cortex-M4 simulator"
  tools = "Python, arm-none-eabi-gcc 13.2.1, clang, pyOCD 0.47.0, Playwright, ffmpeg, pytest"
  toc = true
+++

## Problem

The usual picture says that initialised globals go to `.data`, zeroed ones to `.bss`, constants to Flash and locals to the stack. A real compiler keeps a local in a register, drops an unused static, or merges two string literals. memviz compiles the C file for a Cortex-M and builds the picture from what the compiler produced.

![The C source on the left, and on the right the Flash and SRAM blocks with each declaration in its section.](/images/memviz/memory-map.png)

*The example file, built with clang at -O0 for a Cortex-M33. The static on line 4 was not emitted by the compiler, so it is struck through.*

## What it does

- **Compile mode.** Compiles each file with debug information and reads the object files.
- **ELF mode.** Reads a linked image: real addresses, section sizes, and Flash and RAM usage.
- **Compare mode.** Lists every declaration that two compilers place differently.
- **Output.** An HTML animation, optionally a GIF or MP4, and the placements as JSON.

## How placements are found

Globals and statics come from the DWARF variable entries. In an object file the address is followed through its relocation to the symbol and its section. Locals and parameters are read from their DWARF location: a frame offset means stack, a register number means register, and no location means the variable was optimised away.

Two things cannot be read from a binary: string literals without a DWARF entry, and the size of a `malloc` block. They are found by content and from the source text, and marked as inferred. memviz does not guess a location.

## Verification

- **On the host.** A matrix test compiles every fixture for Cortex-M0, M4 and M33 at -O0, -O2 and -Os, and checks every placement against `objdump -t`. The gcc and clang matrices pass.
- **On a board.** `memviz verify` builds a minimal firmware, backs up the flash range it will program, flashes it, halts in `main()` and inside the functions, and reads memory through the debug probe. It checks `.data` initial values, that `.bss` reads zero, the constants in Flash, stack locals at their frame offsets, the `malloc` pointer, and parameters in their argument registers.

Result on an STM32H573I-DK on 11 December 2026, built with clang:

| Program | Checks passed |
|---|---|
| `placements.c` (test fixture) | 23 of 23 |
| `example.c` | 18 of 18 |

Each run backed up the first 8 KB of flash and restored it byte for byte. The tool writes no option bytes, readout protection or lock bits, and refuses to run if TrustZone is enabled on the chip.

## In a build pipeline

Version 0.2.0 adds the two checks that firmware teams run on every build.

- `memviz report` reads a linked ELF and its linker map and prints Flash and RAM usage per region, section sizes, the largest symbols and a table of bytes per source file. A budget such as `--budget flash=90%` or `--budget .bss=16K` makes the command exit with a non-zero code when it is exceeded, so a continuous integration job fails.
- `memviz diff old.elf new.elf` compares two builds: region and section deltas, symbols added, removed or resized, and the per-file deltas. `--fail-on-growth ram=0` turns it into a gate.

Both print text, Markdown, JSON or CSV. The Markdown is written for a pull request comment: one headline with the totals, then the tables. Per-file attribution comes from GNU ld, armlink or IAR map files, with the DWARF compile units as the fallback when there is no map. The repository documents a GitHub Actions and a GitLab CI job that post the diff on each pull request.

The numbers are checked in the test suite against `arm-none-eabi-size` on builds made with arm-none-eabi-gcc, including a build with a deliberately grown array that the diff has to report with the right delta.

## Version 0.3.0

Version 0.3.0 renames the package and adds two experimental commands. Source: the changelog and README of the memviz repository.

- **Name.** The distribution is `memviz-mcu`, because the plain name `memviz` on PyPI belongs to an unrelated C++ project. The Python import is `memviz_mcu`. The commands `memviz` and `memviz-mcu` are the same program. There is no `memviz` import compatibility module.
- **Install.** There is no PyPI upload and no 0.3.0 release tag yet; 0.3.0 is on the default branch. Install from the GitHub repository (`pip install` from a clone, or pipx or uv pointed at it). Once the upload exists, `pipx install memviz-mcu` will work.
- **Stable features.** `report`, `diff` and the budgets described above.
- **`memviz presence` (experimental).** A static check whether a named function is linked into an image, from the symbol table, the GNU ld map and DWARF. It answers present, absent (with a reason: object not linked, section discarded, compiled out) or inconclusive. It makes no statement about reachability or about vulnerabilities.
- **`memviz tz` (experimental).** A lint of the TrustZone-M boundary of a linked secure image: stray gateways, misplaced non-secure-callable regions, region overlaps and pointer parameters. It is a lint, not proof that a boundary is safe.

### Why both are experimental

Both commands went through two blind rounds. In each round the corpus and the acceptance numbers were written down before memviz ran on any input. Both rounds FAILED. Source: the written results of the two rounds.

| Frozen acceptance number | Wanted | Round 1 | Round 2 |
|---|---|---|---|
| False `absent` answers | 0 | 10 rows, from 6 inputs | 11 answers from 8 images (of 1,164 questions about functions that are in a valid image) |
| False ok or no_findings | 0 | 3 rows (one unsafe: a `-g1` image where a pointer parameter was not visible) | 0 of 88 valid images with a defect |
| Tracebacks or hangs | 0 | 62 runs from 8 inputs, all in `presence` | 0 tracebacks, but 2 runs hit the 60 s limit (`tz` on one damaged file); the frozen rule counts a timeout as a miss |

Round 1: all three numbers missed. Round 2: two of three missed, so the result is FAILED. By the rule set before the run, there is no third round.

What the round 2 corpus still shows, for that corpus only (115 presence images, 97 tz images, 121 damaged inputs, small synthetic programs, one toolchain family):

- `presence` answered `absent` for 225 of 773 questions about functions that are not in the image, and left 546 inconclusive. Two answers for such functions were a wrong `present`.
- `tz` reported a failure or a review item for 70 of 88 seeded defects (80 %); the other 18 were marked as not checked. The 80 % is for seeded shapes and is not a detection rate for real firmware.

The features remain experimental: use them as hints, not as proof of absence, and do not use `presence` or `tz` as a gate that decides a release.

### Tested and not tested

| Tested | Not tested |
|---|---|
| GNU ld maps, arm-none-eabi-gcc 13.2.1, some objects from clang 18.1.3 | armlink maps and images (parser checked on short excerpts only) |
| `report` and `diff` numbers against `arm-none-eabi-size` | IAR maps and images (parser checked on short excerpts only) |
| Hardware check on one board (STM32H573I-DK) | Full vendor builds from any vendor toolchain |
| The rule behind `presence`, in the engine of the fwvex study, on Zephyr and MCUboot images (that gate failed) | LLVM linker (LLD) maps |

## Limits

- Locals that live only in registers and `.noinit` values are reported as skipped, not as passed.
- Link-time optimisation and C++ are not supported by `report`, `diff` and the visualiser. `presence` reports link-time optimisation as inconclusive.
- The check on hardware was run on one board.
- The matrix results are for gcc and clang.
- The code is public under the MIT license: [github.com/ismailalitech/memviz](https://github.com/ismailalitech/memviz). It is not on PyPI yet, install it from the repository.
