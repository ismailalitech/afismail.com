+++
title = "Post-quantum firmware verification on an STM32H573"
description = "Adding ML-DSA-65 signature checks to the TF-M second-stage bootloader of an STM32H573I-DK, and measuring on the board what it costs in flash, RAM and bootloader run time."
date = '2026-12-23T08:00:00+01:00'
draft = true
weight = 40

[params]
  project = true
  platform = "Arm Cortex-M33 with TrustZone-M (STM32H573)"
  status = "Functional and timing results on a board; 81 hub-power cuts plus 4 test-mode cuts on the non-secure image, none confirmed mid-swap; the only interrupted swaps on a board are 6 of 16 probe resets (warm reset, not power loss) on a spare board with a different bootloader build; emulator and MCUboot simulator runs are models, not hardware"
  problem = "The bootloader of a Cortex-M33 board checks firmware with a classical signature. An upstream check on 23 December 2026 saw no ML-DSA signature check in the TF-M or MCUboot boot path; it did find ML-DSA options in another open bootloader, wolfBoot. It was not a search for published measurements, so it does not show whether such numbers exist for this class of chip. This project measures the cost on one board."
  role = "Designed and built the whole study: the ML-DSA-65 verify path in the second-stage bootloader (BL2), the image signing tool, the host test matrix, the on-target negative tests and the measurements."
  result = "Three BL2 variants (classical, ML-DSA-65 only, hybrid) built and run on one board. Over 10 boots per variant, BL2 took 83.1 million cycles from the start of its main() to the jump with ML-DSA-65 only, 351.1 million in the ECDSA P-256 baseline and 366.7 million in hybrid. The software ECDSA check dominates this time: about 70.9 million cycles (284 ms) per verify, against about 3.94 million (15.8 ms) for ML-DSA-65 (both derived). Software ECDSA P-256 (p256-m) is the baseline and dominates the hybrid BL2 time. The BL2 stack peak rises from 1.7 KB to 16.2 to 16.3 KB."
  hardware = "STM32H573I-DK (Cortex-M33), ST-LINK, product state Open, dummy provisioning, throwaway test keys"
  tools = "TF-M 2.3.x, MCUboot, mldsa-native v2.1.0, arm-none-eabi-gcc 14.3, STM32CubeProgrammer, Python, OpenSSL (host tests only)"
  parts_note = "Each part holds one or two pages."
  toc = true
+++

## Problem

The second-stage bootloader (BL2) of TF-M decides whether the secure and non-secure images may run. On the STM32H573 build used here it checks an ECDSA P-256 signature over the image hash. A signature scheme that a quantum computer could break is a long-term risk for firmware that stays in the field for many years.

As of 23 December 2026, an upstream check found no ML-DSA in the TF-M 2.3 boot code: the MCUboot pull request for LMS was still open and the issue asking for an ML-DSA key type had no pull request. So the check gave no ML-DSA boot path in TF-M or MCUboot to start from, and this project builds one for a single board and measures it.

## What was built

- Three BL2 variants from one source tree: the unchanged **baseline** (ECDSA P-256), **ML-DSA-65 only**, and **hybrid** (both signatures must verify).
- A new signature TLV, type 0x00A1, in the vendor-reserved range of the MCUboot image format.
- A host signing tool and script that append the ML-DSA-65 signature to an MCUboot-format image.
- A host test matrix of 78 cases that runs the BL2 validation code against good and tampered images.
- On-target tests on the board and a measurement campaign: 10 boots per variant.

## How results are labelled

Every number on these pages carries its origin:

| Label | Meaning |
|---|---|
| measured on the board | taken on the STM32H573I-DK with the cycle counter, 10 boots per variant; cycles run from the start of BL2 main() to the jump |
| host test | produced by running code on a PC; no claim about the board |
| static estimate | computed from the build (sizes, stack analysis), not measured |
| design | a decision or a plan, not a result |

## What is and is not claimed

This is functional and timing evidence on one board in the Open product state, with dummy provisioning and throwaway test keys. It is **not** a secure-boot claim and **not** a claim that the device resists a quantum attack as a whole: the vendor boot ROM stays classical and the first stage is unchanged. The stock numbers are for this software-crypto build only. The details are in [Limits](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p07-limits/).

## Pages

1. [What and why](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/why-and-design/p01-what-and-why/)
2. [Design decisions](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/why-and-design/p02-design-decisions/)
3. [Build and tooling](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/build/p03-build-and-tooling/)
4. [Results on the board](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p04-results-on-the-board/)
5. [Tests and review](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p05-tests-and-review/)
6. [Power-cut tests](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/)
7. [Limits and what is not claimed](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p07-limits/)
8. [Reproduce](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p08-reproduce/)

## Status

- Done: the three variants build; the hybrid variant rejects images without the new TLV (step 1) and boots the existing firmware once both images carry it (step 2); two on-target negative tests (wrong key, flipped bit) were rejected; a 10-boot measurement campaign per variant (measured on the board); a 78-case host matrix with 0 mismatches (host test); a separate AI-assisted review; its high and medium findings were fixed, four low ones are open.
- Done, with weak evidence: power-cut tests on the board. 81 hub-power cuts on the non-secure image gave 79 class B (new image boots), 1 class R (NV counter flag, probably a test-tool bug), 1 class X (run stopped, no result) and 0 F or G. Four cuts in test-swap mode were all class C (old image back). No cut is confirmed to have interrupted a swap; the reasons are on the power-cut page.
- Mid-swap evidence: none from the BL2 on this board. The only interrupted swaps seen on a board come from a run of 16 probe resets (a warm reset, not power loss) on a spare board running plain MCUboot, not this BL2: all 16 recovered, but only 6 landed inside the swap (the next boot resumed it); the other 10 landed before it. See the power-cut page.
- Emulator: this BL2 was also cut in a patched STM32H563 model. All cuts of the unmodified build recovered to the new image (BL2 validated both images and jumped; the non-secure application never ran), and two builds with a planted bug were caught (rows L05 to L12 on the power-cut page). This is simulation, not the board.
- Simulator: the upstream MCUboot simulator with ECDSA signatures passed its core tests in four upgrade modes (rows L01 to L04 on the power-cut page). ML-DSA-65 was added to it too, but the full logs were not kept, so those runs are unverified and no counts are given. This is a flash model, not hardware, and says nothing about timing or stack on a chip.
- Not done: confirmed mid-swap and mid-revert cuts, any swap of the secure image, stack and timing under fault injection, the ML-DSA-only variant as the default boot path, and anything about the vendor boot ROM.
- Restore: decided not to write flash now; the two NV counter words stay as they are (a write back would be a rollback) and the board stays on the marker build until the owner's go.
- Factory state of the board is restored only at the very end of the work on this board family.
