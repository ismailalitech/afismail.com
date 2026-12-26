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

## Step 1: the hybrid BL2 rejects images that lack the ML-DSA signature

The hybrid BL2 was written to the board alone, with the images that were already there (ECDSA only, no 0x00A1 TLV). It starts, reports the signature type, finds the primary image magic good, and then refuses both image checks. The firmware does not start. This is the intended behaviour: in hybrid, a missing 0x00A1 TLV is a rejection. Console lines captured on the board (filtered lines only):

```
[INF] Starting bootloader
[INF] PSA Crypto init done, sig_type: HYBRID
[INF] Primary image: magic=good, swap_type=0x1, copy_done=0x3, image_ok=0x3
[INF] Boot source: primary slot
[INF] Image index: 1, Swap type: none
[ERR] Image in the primary slot is not valid!
[ERR] Image in the primary slot is not valid!
[ERR] Unable to find bootable image
```

Reading the flash back under reset after this boot showed no sector changed: images, counters and emulated OTP were identical to the backup.

## Step 2: the hybrid BL2 accepts hybrid-signed images and boots the firmware

The ML-DSA-65 signature was then appended to both images (secure image with the secure test key, non-secure image with the non-secure test key, ECDSA TLV kept) and only the two flash sectors that change were rewritten, with verify. BL2 validates image index 1 and then index 0, chain-loads and the existing firmware (the Aegis prover) prints its ready line:

```
[INF] PSA Crypto init done, sig_type: HYBRID
[INF] Image index: 1, Swap type: none
[INF] Image index: 0, Swap type: none
[INF] Bootloader chainload address offset: 0x38000
[INF] Image version: v2.3.0
[INF] Jumping to the first image slot
AEGIS-PROVER 0.6.0 ready
```

This is a functional result on one board with test keys and dummy provisioning. It is not a secure-boot claim.

## On-target negative tests

Measured on the board by rewriting one sector of the secure image, resetting and reading the console:

| Test | Result |
|---|---|
| Secure image signed with the non-secure test key | rejected: image not valid, no bootable image (this one case was rejected on the board; the reverse, the non-secure image signed with the secure key, was not run there) |
| Secure image with one flipped signature bit | rejected, same message |
| Secure image restored to the good hybrid image | chain-loads and the firmware starts |

Wrong key (the images are validated, index 1 first, then the secure image fails):

```
[INF] PSA Crypto init done, sig_type: HYBRID
[INF] Image index: 1, Swap type: none
[INF] Image index: 0, Swap type: none
[ERR] Image in the primary slot is not valid!
[ERR] Image in the primary slot is not valid!
[ERR] Unable to find bootable image
```

One flipped signature bit (the same two closing lines):

```
[ERR] Image in the primary slot is not valid!
[ERR] Unable to find bootable image
```

## Boot cost, 10 boots per variant

The report line is printed by BL2 just before the jump. Cycles are counted from the start of BL2 main() to the jump with the Cortex-M33 cycle counter (DWT); the boot ROM and the startup code before main() are not counted. The timed builds are the three variants plus the measurement code, so the timed baseline is not the byte-identical stock binary. The same hybrid-signed images were used for all three variants. Times in the last column are a **derived estimate** (cycles divided by about 250 MHz, see below), not a separate measurement.

| Variant | Min cycles | Mean cycles | Max cycles | Time at about 250 MHz (derived estimate) | Cycles in signature validation | ML-DSA-65 cycles (both images) | Stack high-water |
|---|---|---|---|---|---|---|---|
| baseline (ECDSA P-256) | 351,139,455 | 351,147,272 | 351,152,982 | about 1.40 s | 336,227,372 | not applicable | 1,680 B |
| ML-DSA-65 only | 83,055,079 | 83,059,568 | 83,064,013 | about 0.33 s | 68,074,859 | 15,763,134 | 16,168 B |
| hybrid | 366,699,679 | 366,707,847 | 366,713,200 | about 1.47 s | 351,739,193 | 15,772,408 | 16,296 B |

The validation cycles, the ML-DSA-65 cycles and the stack mark were identical in all 10 boots of each variant; only the count from main() to the jump varied, by at most 0.011 %.

![Mean cycles from the start of BL2 main() to the jump for the three BL2 variants: baseline 351.1 million, ML-DSA-65 only 83.1 million, hybrid 366.7 million, with minimum and maximum of 10 boots each.](/images/pqboot/boot-cycles.svg)

*Figure: measured on the board, 10 boots per variant.*

![Stack high-water mark per variant: baseline 1,680 bytes of 8 KB, ML-DSA-65 only 16,168 bytes of 24 KB, hybrid 16,296 bytes of 24 KB.](/images/pqboot/stack-high-water.svg)

*Figure: measured on the board (high-water mark) against the configured BL2 stack sizes.*

## Derived figures (estimates)

| Figure | Value | How it was obtained |
|---|---|---|
| BL2 clock | about 250 MHz | console wall time of 1.556 s for 366.7 M cycles, including about 0.09 s of UART logging |
| ML-DSA-65 verify | about 3.94 M cycles per verify, about 15.8 ms (7.9 M cycles, 31.5 ms per image per boot) | 15.76 M cycles per boot, at the estimated clock; each boot validates every image twice (MCUBOOT_BOOTSTRAP and MCUBOOT_VALIDATE_PRIMARY_SLOT), so 2 images are 4 verifies. From source and console; calls were not counted on the target |
| ECDSA P-256 verify (software, p256-m) | about 70.9 M cycles per verify, about 284 ms | same accounting, about 283.7 M cycles per boot |
| Start of BL2 main() to the jump | about 1.40 s (baseline), about 0.33 s (ML-DSA-65 only), about 1.47 s (hybrid) | measured cycles at the estimated clock |

## Finding: the software ECDSA check dominates the counted BL2 time

Each boot validates every image twice, so the two images are verified four times. ML-DSA-65 verification costs about 3.94 million cycles per verify (about 15.8 ms at 250 MHz, derived); that is about 7.9 million cycles (31.5 ms) per image per boot. The stock software ECDSA P-256 check (p256-m) costs about 70.9 million cycles (about 284 ms) per verify, about 283.7 million per boot, and dominates the counted BL2 time (77 % of the cycles from main() to the jump in the hybrid build). So the ML-DSA-65-only BL2 reaches the jump in 83.1 M cycles against 351.1 M for the baseline, about 4.2 times fewer, and the hybrid build, which does both, is slightly slower than the baseline (366.7 M).

Caveats, all of which matter:

- **Software crypto.** ECDSA P-256 runs in software here. With a hardware accelerator or a faster library the baseline would be much quicker and the comparison would change. The result says "ML-DSA-65 is cheap next to slow software ECDSA", not "ML-DSA-65 is faster than ECDSA".
- **This build configuration only**, on one board at one clock setting.
- **UART logging is inside the cycle count.** The lines printed before the report line cost cycles in all variants alike, at a few ms per line (calculated for 115,200 baud; about 0.09 s in total).
- **Test keys and dummy provisioning**, product state Open. No production key handling is measured.
- The clock figure and all times in seconds are derived estimates from one wall-time check.

The static stack estimates (16,144 and 16,272 B) match the measured high-water marks (16,168 and 16,296 B) to within 24 B.

## Flash, RAM and size

Sizes are in [Build and tooling](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/build/p03-build-and-tooling/) (static estimate): BL2 flash use rises from 48.2 % to 56.9 % (ML-DSA-65 only) and 60.4 % (hybrid) of the 96 KB area, and RAM use from 39.8 % to about 65 % of the 63 KB region.

![BL2 flash and SRAM2 use for the three variants.](/images/pqboot/bl2-memory.svg)

*Figure: static estimate from the builds, not measured on the board.*
