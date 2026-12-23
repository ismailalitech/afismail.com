+++
title = "Build and tooling"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "How the three BL2 variants are built, what the 0x00A1 signature TLV looks like, how images are signed, and what the test keys are."
weight = 30

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

## The three variants

A build script produces each variant from copies of the TF-M 2.3.x tree and MCUboot plus mldsa-native v2.1.0, using arm-none-eabi-gcc 14.3. Two patches carry the change: one for MCUboot and one for the TF-M BL2 build. About two minutes per variant.

**Static estimate** (from the builds; BL2 flash area 96 KB, BL2 RAM region 63 KB):

| Variant | Flash used | RAM used | MSP stack | Static worst-case stack |
|---|---|---|---|---|
| baseline (ECDSA P-256) | 47,420 B (48.2 %) | 25,704 B (39.8 %) | 8 KB | 1,656 B |
| ML-DSA-65 only | 55,956 B (56.9 %) | 41,968 B (65.1 %) | 24 KB | 16,144 B |
| hybrid | 59,404 B (60.4 %) | 42,088 B (65.2 %) | 24 KB | 16,272 B |

The ML-DSA-65-only build still carries the stock ECDSA crypto configuration, so its flash could be trimmed further.

## What the patches change

- **MCUboot:** a new TLV type `IMAGE_TLV_MLDSA65` = 0x00A1; a widened TLV buffer (3,309 bytes only in hybrid, unchanged for every stock mode); a new source file for the pure ML-DSA-65 check; the ML-DSA-65-only mode with an embedded key; the hybrid mode, in which both signatures must verify and a missing 0x00A1 TLV is a rejection.
- **TF-M BL2 build:** the signature type accepts `MLDSA65` and `HYBRID`; the mldsa-native unit and its low-RAM configuration; placeholder provisioning slots; the stack size of 24 KB for the post-quantum variants of this board only.
- **After review:** an unknown signature type stops the CMake configure step with an error, and a second 0x00A1 TLV, or a second ECDSA TLV in hybrid, is rejected.

## The signature TLV

An image is the header, the body, the protected TLV area and the unprotected TLV area. The hash covers the first three. The new signature is an unprotected TLV, so adding it adds 3,313 bytes (3,309 plus a 4-byte TLV header).

```
[header][body][protected TLVs]          all hashed (SHA-256)
[unprotected TLVs]
   0x10    SHA-256 (32 B)
   0x02    public key (stock; ignored for ML-DSA)
   0x22    ECDSA signature (kept only in hybrid)
   0x00A1  ML-DSA-65 signature (3,309 B)
```

The allow-list for TLVs in the target BL2 configuration must permit 0x00A1. The secure image has only 4,547 bytes free after the new TLV is added, which was checked against the swap trailer before the first write.

## Signing tool

The ML-DSA-65 tool offers `keygen`, `sign` and `verify` (sizes: public key 1,952 B, secret key 4,032 B, signature 3,309 B). A Python script, `sign_image.py`, computes the image hash as MCUboot does, signs it and writes the 0x00A1 TLV. By default it drops the ECDSA TLV (post-quantum only image); `--hybrid` keeps it. It also dumps and verifies images and can set the security counter. No build step of the stock `imgtool` adds the TLV, so images must go through this script. A second script builds seven negative image variants for tests.

## Test keys

All keys in the tree are **throwaway TEST keys for a bench**: seeds are fixed trivial bytes, there is one pair for the secure image and one for the non-secure image, and the public halves are compiled into BL2. The board runs with dummy provisioning. Nothing here is a production key and nothing about the key handling is a claim about a real product.
