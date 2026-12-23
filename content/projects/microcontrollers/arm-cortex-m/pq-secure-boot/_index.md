+++
title = "Post-quantum firmware verification on an STM32H573"
description = "Adding ML-DSA-65 signature checks to the TF-M second-stage bootloader of an STM32H573I-DK, and measuring on the board what it costs in flash, RAM and boot time."
date = '2026-12-23T08:00:00+01:00'
draft = true
weight = 40

[params]
  project = true
  platform = "Arm Cortex-M33 with TrustZone-M (STM32H573)"
  status = "Functional and timing results on a board; power-cut tests planned, not yet done"
  problem = "The bootloader of a Cortex-M33 board checks firmware with a classical signature. No upstream TF-M or MCUboot release has a post-quantum signature in its boot path, so the cost of adding one on this class of chip is not published as measured numbers."
  role = "Designed and built the whole study: the ML-DSA-65 verify path in the second-stage bootloader (BL2), the image signing tool, the host test matrix, the on-target negative tests and the measurements."
  result = "Three BL2 variants (classical, ML-DSA-65 only, hybrid) built and run on one board. In the 10-boot campaign, ML-DSA-65 verification took about 7.9 million cycles per image and 16.2 to 16.3 KB of stack, and BL2 spent 83.1 million cycles to reach the jump against 351.1 million for the stock ECDSA P-256 build."
  hardware = "STM32H573I-DK (Cortex-M33), ST-LINK, product state Open, dummy provisioning, throwaway test keys"
  tools = "TF-M 2.3.x, MCUboot, mldsa-native v2.1.0, arm-none-eabi-gcc 14.3, STM32CubeProgrammer, Python, OpenSSL (host tests only)"
  parts_note = "Each part holds one or two pages."
  toc = true
+++

## Problem

The second-stage bootloader (BL2) of TF-M decides whether the secure and non-secure images may run. On the STM32H573 build used here it checks an ECDSA P-256 signature over the image hash. A signature scheme that a quantum computer could break is a long-term risk for firmware that stays in the field for many years.

As of 23 December 2026, an upstream check found no ML-DSA in the TF-M 2.3 boot code: the MCUboot pull request for LMS was still open and the issue asking for an ML-DSA key type had no pull request. So there is no upstream boot chain to copy, and this project builds one for a single board and measures it.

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
| measured on the board | taken on the STM32H573I-DK with the cycle counter, 10 boots per variant |
| host test | produced by running code on a PC; no claim about the board |
| static estimate | computed from the build (sizes, stack analysis), not measured |
| design | a decision or a plan, not a result |

## What is and is not claimed

This is functional and timing evidence on one board in the Open product state, with dummy provisioning and throwaway test keys. It is **not** a secure-boot claim and **not** a quantum-safe-device claim: the vendor boot ROM stays classical and the first stage is unchanged. The stock numbers are for this software-crypto build only. The details are in [Limits](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p07-limits/).

## Pages

1. [What and why](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/why-and-design/p01-what-and-why/)
2. [Design decisions](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/why-and-design/p02-design-decisions/)
3. [Build and tooling](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/build/p03-build-and-tooling/)
4. [Results on the board](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p04-results-on-the-board/)
5. [Tests and review](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p05-tests-and-review/)
6. [Power-cut tests (planned)](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/)
7. [Limits and what is not claimed](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p07-limits/)
8. [Reproduce](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p08-reproduce/)

## Status

- Done: the three variants build; the hybrid variant boots the existing firmware on the board and rejects images without the new TLV; two on-target negative tests were rejected; a 10-boot measurement campaign per variant (measured on the board); a 78-case host matrix with 0 mismatches (host test); an independent review whose findings were fixed.
- Not done: power-cut tests (planned, no results), swap and rollback tests with the larger signature area, stack and timing under fault injection, the ML-DSA-only variant as the default boot path, and anything about the vendor boot ROM.
- Factory state of the board is restored only at the very end of the work on this board family.

<!--
TODO figures (placeholders, no fake images):
1. Section "Results on the board": bar chart of boot-to-jump cycles per variant (baseline 351.1M, ML-DSA-65 83.1M, hybrid 366.7M), tool: matplotlib or easel chart from results/{baseline,mldsa65,hybrid}.txt.
2. Section "Results on the board": console boot log of each variant, tool: serial terminal capture on the board console at 115200; keep only the extracted lines, no MAC address, no serial numbers.
3. Section "Tests and review": host test matrix output (78 PASS), tool: terminal screenshot of `python3 -I run_matrix.py` in hosttest.
4. Section "Tests and review": console capture of the on-target negative tests (wrong key, flipped bit, then restored image).
5. Section "Build and tooling": diagram of the image layout with the 0x00A1 TLV after the SHA-256 TLV, from the TLV layout in streamB README (SVG).
6. Section "Design decisions": diagram of the BL2 SRAM2 region with the 24 KB stack, from the static estimate.
7. Section "Power-cut tests (planned)": outcome chart by class A to G per phase, later, once the campaign has run.
-->
