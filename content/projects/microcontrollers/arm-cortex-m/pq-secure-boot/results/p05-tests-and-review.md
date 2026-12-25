+++
title = "Tests and review"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "The 78-case host test matrix, a separate AI-assisted review of the bootloader patches and the fixes that followed, and the negative tests on the board."
weight = 50

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

## Host test matrix (host test)

The BL2 validation code from the patched tree is compiled on a PC and run against signed and tampered images, in two modes (ML-DSA-65 only and hybrid), plain, with the TLV allow-list and under AddressSanitizer and UBSan. ECDSA is done with OpenSSL on the host. After the fixes below: **78 cases, 78 pass, 0 mismatches**, no case accepted that should have been rejected.

The cases cover:

- a good image and each of the seven negative variants from the signing tools: body bit flip, signature bit flip, signature made with another key, missing signature TLV, wrong TLV length, truncated TLV area, and a downgraded security counter
- wrong hash TLV and missing hash TLV
- TLV length edited to 0, 3,308, 3,310 and 65,535
- duplicate 0x00A1 TLVs (two identical, two with different keys, three), and duplicate ECDSA TLVs in hybrid
- a signature moved into the protected area, and attacker key and signature TLVs
- hybrid combinations: ML-DSA valid and ECDSA invalid, the reverse, and either TLV removed
- the secure image signed with the non-secure key and the reverse, and image index 2
- a non-volatile counter higher than the image counter

Output of a run on 26 December 2026 (host test; 10 of the 78 case lines and the closing lines; the reason lines are left out):

```
pq  good                                   expected=ACCEPT actual=ACCEPT allowlist=ACCEPT asan=ACCEPT
pq  sb_sig_bitflip                         expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
pq  sb_sig_tlv_missing                     expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
pq  H1_S_image_signed_with_NS_key          expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
hyb good                                   expected=ACCEPT actual=ACCEPT allowlist=ACCEPT asan=ACCEPT
hyb sb_sig_bitflip                         expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
hyb sb_sig_tlv_missing                     expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
hyb H1_NS_image_signed_with_S_key          expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
hyb hyb_ml_valid_ecdsa_invalid             expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
hyb hyb_ecdsa_valid_ml_invalid             expected=REJECT actual=REJECT allowlist=REJECT asan=REJECT
...
MISMATCHES: 0
README written; 78 pass 0 note 0 fail
```

Limits of the matrix: it runs on a PC, it does not exercise per-image ECDSA separation in hybrid (both indexes share one root-key hash in the harness), and it says nothing about timing or memory on the board. A separate host test (`test_hybrid_separation.py`) gives each image index its own root-key hash and checks both signatures per image: 6 of 6 tests pass (host test, 26 December 2026; ECDSA is OpenSSL there too).

## Separate AI-assisted review (design and code review)

A separate AI-assisted review of the patches found no critical issue. In the code and the 26 cases per mode it looked at, on a PC with stubs for flash, image hash, rollback counter, key lookup and ECDSA, it found no path that accepts an image without a verified signature. It ended with the verdict that the build was safe to try on a bench with a test key, dummy provisioning and the stock BL2 ready to restore.

| Finding | Issue | Fix |
|---|---|---|
| H1 (high) | in ML-DSA-only mode one embedded key served every image, so a holder of the non-secure signing key could sign the secure slot | one key per image, selected by image index; an index beyond the key count is rejected |
| M1 | the same weakness in hybrid, softened because ECDSA still separates | same fix |
| M2 | a mistyped signature type with dummy provisioning off builds a BL2 with no signature check (the stock build has the same hole) | CMake stops with an error for unknown types, and a compile-time error if no signature macro is set |
| L1 to L4 | single-branch ML-DSA result in hybrid; 24 KB stack set only for this board; ML-DSA-only with the measured-boot API probably does not compile; embedded key is a test key | not addressed; listed in [Limits](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p07-limits/) |

The high and medium findings were fixed; the four low ones are open.

**Own hardening (D1), not a review finding.** The review looked at duplicate TLVs (the last one wins, as in stock) and judged them not a bypass. The project still changed this: a second 0x00A1 TLV, or a second ECDSA TLV in hybrid, is now rejected.

The review did not verify the real stack peak (measured later), swap with the larger TLV area, or fault injection.

## Other tests

- Library known-answer tests and image tests of the signing tool: 6 of 6 and 39 of 39 pass (host test, run in the working tree; a fresh clone needs the outside inputs listed in [Reproduce](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/limits-reproduce/p08-reproduce/)).
- A BL2 configuration check on the host accepts a good signature and rejects a flipped signature bit, a flipped hash and a non-empty context (host test).
- The negative tests on the board are in [Results on the board](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/results/p04-results-on-the-board/).
