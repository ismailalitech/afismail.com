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
- **After the review (fixes H1 and M2, plus D1, the project's own hardening):**
  - **Per-image ML-DSA keys (H1).** BL2 embeds one test public key per image, index 0 for the secure image and index 1 for the non-secure image, and the check takes the image index as the key index. An index beyond the key count is rejected. Before this fix a single embedded key served every image.
  - **Duplicate TLVs are rejected (D1).** A second 0x00A1 TLV is a rejection in the ML-DSA-65-only and hybrid builds, and so is a second ECDSA (0x22) TLV in hybrid, even if it comes before the key TLV. Stock modes keep their original behaviour (the new code is compiled out).
  - **Unknown signature type is a build error.** The CMake configure step stops with FATAL_ERROR for any type other than empty (stock, no signature), RSA-2048, RSA-3072, EC-P256, EC-P384, MLDSA65 or HYBRID, whether or not dummy provisioning is on, and the C code has an `#error` if no signature macro is set. The stock build had the same hole (a mistyped type silently built a BL2 with no signature check).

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

![Image layout: header, body, protected TLVs and unprotected TLVs, with the SHA-256, ECDSA and ML-DSA-65 signature TLVs.](/images/pqboot/tlv-layout.svg)

*Figure: design, from the signing tool description.*

`MCUBOOT_USE_TLV_ALLOW_LIST` is not defined in this build, so the allow-list is inactive and the 0x00A1 type is accepted for that reason; it is not a requirement of the design. The host tests also ran with the allow-list switched on and passed (host test). The secure image has only 4,547 bytes free after the new TLV is added, which was checked against the swap trailer before the first write.

![BL2 flash area and SRAM2 use for the three variants.](/images/pqboot/bl2-memory.svg)

*Figure: static estimate from the builds, not measured on the board.*

## Instrumentation (test builds only)

The measurement builds add a small amount of code that the stock build does not have:

- **Cycle counter.** The Cortex-M33 cycle counter (DWT CYCCNT) is set to 0 at the start of BL2 main() and read just before the jump, and around the signature checks. The report gives cycles from the start of BL2 main() to the jump (the boot ROM and the startup code before main() are not counted), cycles in validation and cycles in the ML-DSA-65 check.
- **Stack high-water mark.** The stack is filled with a known pattern at the start and scanned for the deepest word that was touched before the jump. It is a high-water mark of the paths that ran, not a proof of the worst case.
- **Report line.** One line is printed before the jump, for example `PQBOOT cyc=... stackhw=... var=HYBRID val=... mldsa=...`. The raw 10-boot lines are the only data used for the results page.
- **Marker build** (for the power-cut work, see [Power-cut tests](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/)). It adds a state line per image, phase markers and a **test-only 3 s delay at BL2 start**, because the serial console of the board comes up 1 to 2 s after power-on. The delay and the extra UART lines (about 1 to 2 ms for a phase marker, more for a state line; calculated for 115,200 baud) change the timing and are not part of any cost figure. A normal boot of the marker build (values replaced by `<n>` where they differ per boot):

```
[INF] Starting bootloader
[INF] PQBOOT delay 3s
[INF] PSA Crypto init done, sig_type: HYBRID
[INF] Image index: 1, Swap type: none
[INF] STATE ver_p=0.0.0 ver_s=255.255.65535 magic_p=1 image_ok_p=3 copy_done_p=3 swap_type=1 src=primary status_idx=1 status_state=1
[INF] Image index: 0, Swap type: none
[INF] STATE ver_p=2.3.0 ver_s=255.255.65535 magic_p=1 image_ok_p=3 copy_done_p=3 swap_type=1 src=primary status_idx=1 status_state=1
[INF] Bootloader chainload address offset: 0x38000
[INF] Image version: v2.3.0
[INF] PQBOOT cyc=<n> stackhw=16328 var=HYBRID val=<n> mldsa=<n>
[INF] PHASE:jump
[INF] Jumping to the first image slot
AEGIS-PROVER 0.6.0 ready
```

The stack mark is 16,328 B with the markers, against 16,296 B for the plain hybrid build.

## Signing tool

The ML-DSA-65 tool offers `keygen`, `sign` and `verify` (sizes: public key 1,952 B, secret key 4,032 B, signature 3,309 B). A Python script, `sign_image.py`, computes the image hash as MCUboot does, signs it and writes the 0x00A1 TLV. By default it drops the ECDSA TLV (post-quantum only image); `--hybrid` keeps it. It also dumps and verifies images and can set the security counter. No build step of the stock `imgtool` adds the TLV, so images must go through this script. A second script builds seven negative image variants for tests.

## Test keys

All keys in the tree are **throwaway TEST keys for a bench**: seeds are fixed trivial bytes, there is one pair for the secure image and one for the non-secure image, and the public halves are compiled into BL2. The board runs with dummy provisioning. Nothing here is a production key and nothing about the key handling is a claim about a real product.
