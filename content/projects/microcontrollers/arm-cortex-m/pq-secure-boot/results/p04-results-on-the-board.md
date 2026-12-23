+++
title = "Results on the board"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "What the three BL2 variants did on an STM32H573I-DK: they boot the same firmware, and the cycle counts and stack use were measured over 10 boots each."
weight = 40

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

All results here are **measured on the board** unless a line says otherwise. Conditions: product state Open, dummy provisioning, throwaway test keys, the same hybrid-signed secure and non-secure images in all three runs, software crypto, no hardware acceleration. The baseline ignores the 0x00A1 TLV and the ML-DSA-65-only variant ignores the ECDSA TLV, so one image set works for all three.

## Functional result

- The hybrid BL2 boots on the board and, with images that lack the 0x00A1 TLV, refuses to start: the console shows the primary image as not valid and no bootable image.
- With the ML-DSA-65 signature appended to both images, BL2 validates image index 1 and then index 0, chain-loads and the existing firmware starts.
- Reading the flash back under reset after the first boot showed no sector changed: images, counters and emulated OTP were identical to the backup.

## Boot cost, 10 boots per variant

The report line is printed by BL2 just before the jump. Cycles are counted from reset to the jump with the Cortex-M33 cycle counter. Spread is the minimum and maximum of 10 boots.

| Variant | Cycles to the jump | Spread (min to max) | Cycles in signature validation | ML-DSA-65 cycles (both images) | Stack high-water |
|---|---|---|---|---|---|
| baseline (ECDSA P-256) | 351.1 M (mean 351,147,272) | 351,139,455 to 351,152,982 | 336,227,372 | not applicable | 1,680 B |
| ML-DSA-65 only | 83.1 M (mean 83,059,568) | 83,055,079 to 83,064,013 | 68,074,859 | 15,763,134 | 16,168 B |
| hybrid | 366.7 M (mean 366,707,847) | 366,699,679 to 366,713,200 | 351,739,193 | 15,772,408 | 16,296 B |

The validation cycles, the ML-DSA-65 cycles and the stack mark were identical in all 10 boots of each variant. The whole boot-to-jump count includes the UART log lines printed on the way (the same lines in every variant, apart from the signature-type text).

## Derived figures (estimates)

| Figure | Value | How it was obtained |
|---|---|---|
| BL2 clock | about 250 MHz | console wall time of 1.556 s for 366.7 M cycles, including about 0.09 s of UART logging |
| ML-DSA-65 verify | about 7.9 M cycles per image, about 31.5 ms | 15.76 M cycles for two images, at the estimated clock |
| Boot to the jump | about 1.40 s (baseline), about 0.33 s (ML-DSA-65 only), about 1.47 s (hybrid) | measured cycles at the estimated clock |

The software ECDSA P-256 check (PSA with mbedTLS) takes about 150 M cycles per image in this build and dominates the baseline. For that reason the ML-DSA-65-only build reaches the jump faster than the stock one. That comparison holds for this build configuration only: another crypto backend or a hardware accelerator for ECDSA would change it.

The static stack estimates (16,144 and 16,272 B) match the measured high-water marks (16,168 and 16,296 B) to within 24 B.

## On-target negative tests

Measured on the board by rewriting one sector of the secure image, resetting and reading the console:

| Test | Result |
|---|---|
| Secure image signed with the non-secure test key | rejected: image not valid, no bootable image (key separation holds on the board) |
| Secure image with one flipped signature bit | rejected, same message |
| Secure image restored to the good hybrid image | chain-loads and the firmware starts |

## Flash, RAM and size

Sizes are in [Build and tooling](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/build/p03-build-and-tooling/) (static estimate): BL2 flash use rises from 48.2 % to 56.9 % (ML-DSA-65 only) and 60.4 % (hybrid) of the 96 KB area, and RAM use from 39.8 % to about 65 % of the 63 KB region.
