+++
title = "The fabric root of trust and its limits"
date = '2026-12-21T00:00:00+01:00'
draft = true
description = "A soft RISC-V root of trust on the Nexys 4. Variant A measures the image and derives the key from it. The secret is a development constant, so it is measured boot and not a protected key."
weight = 20
+++

Evidence level: **L** for variants A and C, **P** for variant B, **S** for the boot ROM in simulation.

## What it is

A NEORV32 v1.13.9 core (RV32IMC with bit-manipulation extensions, 128 KB instruction memory, 256 KB data memory, a
hardware random source) in the fabric of the Nexys 4. The firmware is the Aegis prover. Three bitstreams exist so that
one bad file could not cost the only build:

| Variant | Content | Key from | Label |
|---|---|---|---|
| C | Stock core and stock bootloader, no root-of-trust block | A constant in the firmware image, public | Live; protocol and timing work |
| B | C plus a register block for the secret, stock bootloader | The secret register; the first code to run is mutable | Not run live |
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
- **L**: a one-byte change of the image (a version string) gave another measurement and another key, so a quote from
  the modified image cannot match the enrolled key and measurement.
- **S**: the ROM, in simulation on the real NEORV32 RTL, passed 26 of 26 checks, including that the application reads
  zero for the secret, ignores writes to the locked registers, and that a start without reset is refused.

## Measured numbers on the board (variant C, 100 MHz)

| Operation | Cycles | Time |
|---|---|---|
| ML-DSA-65 key generation | 24.3 million | 0.25 s |
| Signature, average of 5 | 83.5 million | 0.84 s |
| Signature, minimum / maximum of 5 | 33.0 / 201.9 million | 0.33 / 2.0 s |
| Verification | 23.7 million | 0.24 s |
| SHA-256 of the 60.7 KB image | 11.75 million | 0.12 s |

The spread of the signature is the rejection loop. The firmware image uses 60,736 bytes of the 128 KB instruction
memory and about 69 KB of the data memory, with 19.7 KB of stack used.

## Honest limits

- **The secret is a development constant.** It sits in the bitstream source and in the plaintext bitstream. Anyone with
  the bitstream file, a flash dump or JTAG can compute the key of any image offline. The label is `fabric-devkey`.
- Variant A adds a measured-boot chain and key binding. It does not protect against reprogramming over JTAG, a
  modified bitstream (there is no bitstream authentication on this board), fault injection or side channels. The
  software SHA-256 and HMAC in the ROM are not hardened.
- It is not a secure boot, not tamper-resistant and not equivalent to a silicon root of trust.
- Every measured start needs the CPU reset button.
- The simulated ROM did not run the full prover behind it; that chain was checked against a model of the ROM.
- The random source has simple health tests, not a full entropy assessment.
- Variant B has no live run. The soft core is not a post-quantum protected key store; it shows that a measurement can
  decide a key, and the gates can check it.
