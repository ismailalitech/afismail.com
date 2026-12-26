+++
title = "Reproduce"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "Commands and file names to rebuild the variants, run the host tests and sign an image. Board steps are described, not scripted."
weight = 80

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

The code and raw data are not public. This page lists the commands and the layout so that the method can be rebuilt. Paths are relative to the working tree of the project (directories `streamA`, `streamB`, `streamC` and `board`).

## Inputs that are not in the working tree

A fresh clone needs three things from outside before the host tests run in full:

- a checkout of mldsa-native v2.1.0
- the MCUboot and TF-M source tree with the patches applied
- a signed stock TF-M secure image, used as the payload of the matrix

The 39 image checks below were run in the full working tree. In a fresh-clone run, 23 of them ran.

## Build the three BL2 variants

```
cd streamA
./build_variants.sh baseline
./build_variants.sh mldsa65
./build_variants.sh hybrid        # or: ./build_variants.sh all
```

Patches: `patches/0001` (MCUboot) and `patches/0002` (TF-M BL2 build). The timed builds add `patches/0003` (measurement code). Check the baseline: its binary must match the stock build (SHA-256 prefix 3240acdc). The static stack depth tool is `tools/stackdepth.py`.

## Host test matrix

```
cd streamA/hosttest
make && python3 -I run_matrix.py
```

Expected: 78 cases, 78 PASS, 0 NOTE, 0 FAIL.

## Signing tool and tests

```
cd streamB
make            # builds mldsa65_tool
make test       # 6 known-answer checks and 39 image checks

python3 -I sign_image.py sign   --in img.bin --out out.bin --sk sk.bin --hybrid
python3 -I sign_image.py verify --in out.bin --pk pk.bin
python3 -I sign_image.py dump   --in out.bin
```

Use the secure-image test key for the secure image and the non-secure test key for the non-secure image. Negative images: `make_negatives.py good.bin outdir --sk SK --sk2 SK2`.

## Power-cut harness (software model of a bootloader, tests the harness only)

The `fake` device is a small software model of a swap bootloader. It is not the MCUboot simulator and not this BL2, so it has no row in the power-cut table. `--cuts 100` means 100 cuts in each of 5 phases, 500 in total.

```
cd streamC
python3 -I test_harness.py
python3 -I campaign.py --device fake --cuts 100 --seed 1 --out run.jsonl
python3 -I campaign.py --device fake-bug --cuts 100 --seed 1 --out bug.jsonl   # must show class G (139 of 500)
```

## On the board (described, not scripted here)

1. Read the whole flash and the option bytes **under reset** and keep the copy; compare it with the previous backup page by page. A read while TF-M runs returns zeros for secure addresses.
2. **Record of what was done, not an instruction.** On 23 December 2026 the write protection of the BL2 area was lifted for each BL2 write and put back afterwards. This is a rewritable option byte; the option bytes were then read back equal to the values from before the session. The current board safety rule forbids option-byte writes, so this step is excluded now and must not be repeated under that rule. The emulated OTP area was not programmed in this step.
3. Append the signature TLV to both images with `sign_image.py`, and program only the sectors that change.
4. Reset and read the console. For the measurements, an instrumented BL2 prints one report line with cycles, stack high-water and validation cycles before the jump; collect only those lines (consoles also print identifiers that must not be kept).
5. Rollback (planned, not done): program the original BL2 code back, which needs the option-byte write of step 2 and is therefore also forbidden by the current board rule; restore the original sectors from the backup and verify.
