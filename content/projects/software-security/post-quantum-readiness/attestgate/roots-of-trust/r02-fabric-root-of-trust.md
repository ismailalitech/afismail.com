+++
title = "The fabric root of trust and its limits"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "A soft RISC-V root of trust on the Nexys 4. Variant A measures the image and derives the key from it. The secret is a development constant, so it is measured boot and not a protected key."
weight = 20
+++

Evidence level: **L** for variants A and C and for the live COSE evidence, **P** for variant B, **S** for the boot ROM in simulation.

> **Correction, 24 December 2026.** The claims check behind the live COSE result on this page is a separate check in the live script, not the gate 1 code. A review inside this project on 24 December 2026 found the gate 1 claims logic incomplete. The gate 1 code of that time also rejected the 10 stored tokens of this root, because their version string has a suffix. The corrected gate 1 code accepts them. The check of the live script was not tested in that review and was not changed. The 18 attacks are a fixed list, not a measure of coverage. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).

## What it is

A NEORV32 v1.13.9 core (RV32IMC with bit-manipulation extensions, 128 KB instruction memory, 256 KB data memory, a
hardware random source) in the fabric of the Nexys 4. The firmware is the Aegis prover. Three bitstreams exist so that
one bad file could not cost the only build:

| Variant | Content | Key from | Label |
|---|---|---|---|
| C | Stock core and stock bootloader, no root-of-trust block | A constant in the firmware image, public | Live. Protocol and timing work |
| B | C plus a register block for the secret, stock bootloader | The secret register. The first code to run is mutable | Not run live |
| A | B plus a custom boot ROM that measures the image and locks the secrets | The key derived from the secret and the image measurement | Live |

Variant C built for 100 MHz misses setup timing by 35 ps and B by 170 ps. The variant A bitstream used for the live
run is a 50 MHz build. Variant C ran at 100 MHz for the first live gate and for gate 2 although the build did not
close timing, which is stated here and not hidden.

## Measured boot in variant A

After a CPU reset the boot ROM takes the uploaded image, computes its SHA-256 in software, derives a key-derivation
value from the secret, the board's device DNA and that hash with HMAC-SHA256, writes both into the register block and
sets a lock. After the lock the application cannot read the secret and cannot overwrite the measurement or the
derived value, and the ROM wipes the memory outside the image. The prover then derives its ML-DSA-65 key from the
derived value.

- **L**: on the board the ROM printed the measurement, equal to the SHA-256 of the firmware binary, and the prover
  reported a key different from variant C's.
- **L**: the live gate passes with the printed measurement as the reference: 6 requests, 4 tokens, a stable key,
  different signatures for one nonce.
- **L**: a one-byte change of the image (a version string, 0.1.0 to 0.1.1) gave another measurement and another key,
  so a quote from the modified image cannot match the enrolled key and measurement.
- **L**: the ROM printed `RoT: CDI derived, locked` on every measured start. The secret and the derived value are
  never printed.
- **S**: the ROM, in simulation on the real NEORV32 RTL, passed 26 of 26 checks, including that the application reads
  zero for the secret, ignores writes to the locked registers, and that a start without reset is refused.

## Live COSE evidence from variant A

Label **L**. Nexys 4, variant A bitstream at 50 MHz, loaded into SRAM only, the flash never written, 21 December 2026.
The tokens were made twice that day. The results below are from the second run, after the firmware stopped putting
the FPGA's device identifier into the tokens (see [why](#the-tokens-were-made-again)).

The prover firmware has a command `PQEAT <nonce>`. It is not new code: it is the Aegis SDK core's own COSE and EAT
encoder, switched on at build time. The reply is a COSE_Sign1 of 3,612 bytes: algorithm -49 (ML-DSA-65, pure, empty
context, hedged), a key id that is the SHA-256 thumbprint of the public key, the nonce, a UEID bound to the key, the
profile, one measured component and an intended-use claim. One text field carries the root-of-trust mode, so that the
mode is under the signature. The image is 63.3 KB of the 128 KB instruction memory. Signing took 1.4 to 17.6 s at
50 MHz, the spread being the rejection loop.

**Result: 10 of 10 fresh tokens accepted, 18 of 18 attacks rejected**, in 13 requests. The saved tokens re-verify offline
10 of 10. For the first build the same checks also passed on the PC and under RISC-V emulation (4 of 4 tokens,
18 of 18 attacks each).
With the stock library alone and a trusted key, the split of the 18 attacks is:

![Bar of 18 live attacks on the fabric COSE tokens: 14 rejected by the stock go-cose signature check, 4 only by our claims logic](/attestgate/live-cose-split.svg)

| Who rejects | Attacks |
|---|---|
| Stock go-cose alone (14) | A flipped signature bit at three positions, truncation by one byte and by half, a trailing byte, an altered measurement, nonce or mode text with the old signature, verification with a wrong key, a re-sign under the enrolled key id by another key, algorithm ES256, algorithm ML-DSA-44, algorithm removed |
| Our claims logic only (4) | A re-sign with the attacker's own key and key id, the algorithm placed in the unprotected header, a stale nonce, a replay of an accepted token |

A token is accepted only if the stock library and our claims check both accept. The honest reading: the stock library is
an independent check of the signature and structure. **The claims are validated by our own logic and by no independent
party.** That claims check is the live script's own, not the gate 1 code. The owner's earlier checker was run as a cross-check. It is the same author's code and has no replay cache.

Limits of this result: the root of trust is still the development constant, so a valid token proves the image that
was measured and not a protected key. In variant A the key derives from the image measurement, so this image has a
different key than the 0.1.0 image and than the first COSE build. The RISC-V emulation cannot run the derived-key mode, so that path ran on the PC
model and on the board. The token has no timestamp or expiry claim. Freshness rests on the nonce. Each measured
start needs a reset. Of the other boards, the STM32H573 also emits COSE evidence. The RW612 and the Zynq UltraScale+ do
not in this project.

### The tokens were made again

The first COSE tokens carried the FPGA's device identifier in the text claim with the root-of-trust mode. The
[leak gate](/projects/software-security/post-quantum-readiness/attestgate/gates/g05-ci-gates/) flagged it, and since
the claim is under the signature it could not be removed from the stored tokens. The firmware was changed so that it
does not read the identifier at all. Nothing else changed, and the bitstream is the same. The new image has a new
measurement and therefore a new key, and the gate was run again on the board with the result above.

The key binding was checked again with the new image:

| Step | Image | Key |
|---|---|---|
| First load, the gate run | the new image | key 1 |
| Reload of the same image | same | key 1 |
| A scratch copy with one text byte changed | different | another key |
| Reload of the real image | same as the first | key 1 |

The key is stable for the same image and different for a modified one. The hashes are not printed here, because they
name the enrolled key of a live device.

## Measured numbers on the board (variant C, 100 MHz)

| Operation | Cycles | Time |
|---|---|---|
| ML-DSA-65 key generation | 24.3 million | 0.25 s |
| Signature, average of 5 | 83.5 million | 0.84 s |
| Signature, minimum / maximum of 5 | 33.0 / 201.9 million | 0.33 / 2.0 s |
| Signature, mean of the 1,593 signatures of gate 2 | about 150 million | about 1.5 s |
| Verification | 23.7 million | 0.24 s |
| SHA-256 of the 60.7 KB image | 11.75 million | 0.12 s |

The spread of the signature is the rejection loop. Five signatures give a low average. The gate 2 mean follows
from its cycle counts: 33.49 million cycles for one attempt and about 28.5 million for each further attempt, at a
mean of 5.10 attempts. The firmware image uses 60,736 bytes of the 128 KB instruction
memory and about 69 KB of the data memory, with 19.7 KB of stack used.

## Honest limits

- Live COSE evidence is checked by our own claims logic. No independent party validates the claims. The check is the
  live script's own and was not part of the review of 24 December 2026.
- **The secret is a development constant.** It sits in the bitstream source and in the plaintext bitstream. Anyone with
  the bitstream file, a flash dump or JTAG can compute the key of any image offline. The label is `fabric-devkey`.
- Variant A adds a measured-boot chain and key binding. It does not protect against reprogramming over JTAG, a
  modified bitstream (there is no bitstream authentication on this board), fault injection or side channels. The
  software SHA-256 and HMAC in the ROM are not hardened.
- It is not a secure boot, not tamper-resistant and not equivalent to a silicon root of trust.
- Every measured start needs the CPU reset button.
- The simulated ROM did not run the full prover behind it. That chain was checked against a model of the ROM.
- The random source has simple health tests, not a full entropy assessment.
- Variant B has no live run. The soft core is not a post-quantum protected key store. It shows that a measurement can
  decide a key, and the gates can check it.
