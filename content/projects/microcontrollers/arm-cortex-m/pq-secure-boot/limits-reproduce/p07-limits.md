+++
title = "Limits and what is not claimed"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "What the evidence does and does not show."
weight = 70

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

## Not claimed

- **Not a secure-boot claim.** The board is in the Open product state with dummy provisioning and throwaway test keys. Debug access is open and keys are not protected.
- **Not a device that resists a quantum attack as a whole.** The vendor boot ROM and the first-stage chain stay classical. BL2 itself is not signature-checked by a post-quantum scheme. The result is about what one bootloader stage costs and does.
- **No novelty claim.** Nothing is claimed beyond the upstream state recorded on 23 Dec 2026.
- **Power-loss behaviour is not shown to be sound.** 81 hub-power cuts on the non-secure image gave 0 F or G in the 80 with a result and one NV counter flag, but none is confirmed to have interrupted a swap. Four more cuts in test-swap mode (revert path) are not mid-swap either, and the secure image has none. The only interrupted swaps seen on a board are 6 of 16 probe resets (warm reset, not power loss) on a spare board with plain MCUboot, not this BL2 (see [power-cut tests](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/)).
- **The emulator runs are simulation, not hardware.** They cut this BL2 in a patched STM32H563 model, not on the STM32H573 of the board.
- **The MCUboot simulator is a flash model, not hardware.** Its power cuts fall between flash operations on a host x86-64 build with test keys. The counts given are for ECDSA signatures (rows L01 to L04); the ML-DSA-65 runs are unverified and have no counts (N1). They say nothing about a real STM32H5 flash, stack, timing or flash size.
- **Not a comparison with vendor solutions.**

## Limits of the numbers

- One board, one clock setting, one build configuration. The baseline is slow because ECDSA P-256 runs in software here; with hardware acceleration the comparison would change.
- The clock and the times in seconds are estimates derived from one wall-time check, not measured separately.
- Cycles are counted from the start of BL2 main() to the jump. They include UART logging and leave out the boot ROM and the startup code before main().
- Stack figures are a high-water mark of the paths that ran, not a proof of the worst case.
- Ten boots per variant show very small spread, but ten boots are not a distribution of conditions such as temperature or supply.

## Limits of the design

- No key rotation; keys are compiled into BL2.
- The ML-DSA-65-only variant carries unused ECDSA configuration.
- In hybrid, the ML-DSA result is a single branch check, like the stock ECDSA path.
- The 24 KB stack is set for this board only.
- ML-DSA-only mode with the measured-boot API probably does not compile.
- No fault-injection or side-channel testing.
- The counters are emulated in flash: functional demonstration, not a hardware anti-rollback claim.
- The host matrix uses one root-key hash for both image indexes in hybrid; a separate host test uses one per image.
- Swap and revert with the larger signature area ran on the board for the non-secure image only; the secure image has not been swapped.
