+++
title = "Design decisions"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "The choices made before building: three variants, pure ML-DSA-65 over the image hash, per-image keys, a larger stack, and a new vendor-range TLV."
weight = 20

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

All entries on this page are **design** unless a line says otherwise.

## Three variants, one source tree

1. **Baseline:** the stock ECDSA P-256 BL2, unchanged. Its binary is byte-identical to the stock build (SHA-256 prefix 3240acdc), which is the control.
2. **ML-DSA-65 only:** BL2 verifies only the new signature.
3. **Hybrid:** the stock ECDSA flow runs and a second signature, ML-DSA-65, must also verify. An image without the new TLV is rejected.

Build order followed this list, so each step has a reference.

## Signature: pure ML-DSA-65 over the existing image hash

The signed message is the 32-byte SHA-256 image hash that MCUboot already computes (header, body and protected TLV area). The signature is pure ML-DSA-65 with an empty context. The signature is 3,309 bytes and the public key 1,952 bytes. The library is mldsa-native v2.1.0, built verify-only: no key generation, no signing, no randomised API.

## Keys: embedded, one per image

The full 1,952-byte public key is embedded in BL2, so no key TLV is used for ML-DSA. After a separate AI-assisted review (see [Tests and review](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p05-tests-and-review/)) there is one key per image slot, selected by the image index: index 0 is the secure image and index 1 the non-secure image. No key rotation is provided; that is a stated limit.

## Stack: a bigger BL2 stack, not a stack switch

First idea: run verification on a dedicated stack in another SRAM block. A compile-only check (**static estimate**) with the library's reduced-RAM configuration cut the verify frame from 43,256 bytes to 10,560 bytes and the code from 8,708 to 8,132 bytes. That fits in the BL2 data region (SRAM2, about 63 KB), so the simpler choice won: the BL2 main stack grows from 8 KB to 24 KB in the post-quantum variants only. The speed cost of the reduced-RAM configuration was not measured separately.

## New TLV in the vendor range

The signature goes in TLV type 0x00A1, inside the vendor-reserved range 0x00A0 to 0x00FF of the MCUboot image header. The free but unreserved types in the 0x26 to 0x2F range were not used. The signature buffer, which was sized for 32, 64 or 128 bytes, had to be widened for the 3,309-byte signature, and the expected-length check had to accept it.

## Update path and counters

The built BL2 uses swap with scratch and revert, and the counters live in emulated OTP flash. The plan keeps both unchanged. This is why a functional demonstration needs no one-time write. It is not a statement about hardware-protected counters.

## Rules for the bench

- Reversible changes only, except flash wear (see the [power-cut page](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/)); one write step at a time, with a backup first and a rollback written down before the write.
- Product state stays Open; no debug-authentication change.
- Backups of this board are read under reset, because a read while TF-M runs returns zeros for addresses that the secure attribution unit marks secure.
