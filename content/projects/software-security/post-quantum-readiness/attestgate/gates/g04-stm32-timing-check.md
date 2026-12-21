+++
title = "Timing check on the STM32H573 core"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "The gate 2 method on a Cortex-M33: 13 pre-registered runs of 1000 ML-DSA-65 signatures in the Secure state. The gate is valid, the stock build passes and the planted branch is flagged. It is a core-level check. A second attempt inside the TF-M secure partition (option B) detected its planted leaks but was underpowered, so that gate is invalid."
weight = 25
+++

Evidence level: **L**, measured on the STM32H573I-DK on 21 December 2026. Label: **core-level timing check**. The code
ran from secure SRAM with TF-M halted, so this is not a measurement inside the TF-M partition. Option B, described at the end of this page, tried that and did not give a valid gate.

## What ran

The [timing gate](/projects/software-security/post-quantum-readiness/attestgate/gates/g02-timing-gate/) of the soft
core, ported to the Cortex-M33. The signing code is mldsa-native v2.0.0 with the same ML-DSA configuration and
compiler flags as the endpoint firmware, plus the two observe-only signing hooks. A small harness was loaded into
secure SRAM over the debug port, the core counted cycles with its own cycle counter in the Secure state, and the board
was reset at the end. Nothing was written to the flash, and a read-only backup of the flash was taken first. All keys
were derived from test seeds. The device key was never used.

Per signature the harness reports the same two gated numbers as on the soft core: `pre_s` (from the call to the first
attempt) and `fin_s` (the accepted attempt), each minus the parts that depend only on public data. The attempt count
and the public parts are recorded but not gated.

## Pre-registration

A pilot of 200 signatures, excluded from the results, set the trace count: the gated `fin_s` had a spread of 0.21
cycles. Then the plan was frozen by checksum before any real data. The checksum was recorded
locally, not deposited with a third party, so the date of the plan rests on the author's word. The plan: 13 runs of 1000 signatures, 13,000 in total, in a
shuffled order, classes drawn per sample by an on-board generator. The first 8 records of each run are dropped. The
flag rule is the one from gate 2 (largest |t| above 4.5, or a Kolmogorov-Smirnov or Mann-Whitney p below 1e-5), and
a leak must show in the full run and in both halves of it. A run without a flag that cannot see an 8-cycle shift is
reported as underpowered, not as a pass.

The gate is valid only if both planted-branch runs are flagged, no A/A run is flagged or inconclusive, and no stock
test run is underpowered.

## Results

Gate **valid**, stock verdict **pass**.

| Runs | Build | Largest abs t over `pre_s` and `fin_s` | Verdict |
|---|---|---|---|
| M1, M2 (fixed against random message) | stock | 1.16 and 1.0 | pass |
| K1, K2 (fixed against random key) | stock | 1.0 and 1.34 | pass |
| H1 (hedged signing) | stock | 0.86 | pass |
| N1, N2 (A/A) | stock | 0.62 and 1.0 | pass |
| P1, P2 (planted branch) | branch | 22.2 and 24.0 | flagged both, both halves |
| PN1, PN2 (A/A on the branch build) | branch | 0.06 and 1.07 | underpowered, not flagged |
| L1 (the loop leak of gate 2) | leak | 18.2 | flagged, reported only |
| T1 (planted table lookup) | table | 2.57 | not flagged, reported only |

- Stock build: `pre_s` was 44,592 cycles in almost every signature (a few at +1 or +2), and `fin_s` 3,395,267 to
  3,395,269 cycles, in every class. The rare +1 or +2 cycles occur in both classes. Their cause is not known.
- The planted branch adds four loop iterations, about 32 cycles, when one bit of a secret value is set. It was flagged with t of 22.2
  and 24.0, and in both halves of each run.
- Total signing time is not gated. It gives |t| of about 22 to 24 in the fixed-message and fixed-key runs, by design,
  because the attempt count differs between the classes. A signature took about 31 million cycles on average in the
  pilot.

## Two results that need a note

**The A/A runs on the branch build are underpowered.** In these runs the planted bit is random in both classes, so the
build varies by about 32 cycles from signature to signature. Its `fin_s` spread is about 15 cycles, so the smallest shift these runs could see is
about 8.3 cycles, just above the 8-cycle target. They did not flag, which is what the validity rule asks of them, but
they are weaker controls than on the soft core.

**The planted table lookup was not detected.** It is one load from a 256-word table indexed by a secret byte. The
instruction cache was on but does not cover SRAM, and from SRAM a load takes the same time for every address, so no timing difference was expected here. It was
run for information only. It does not show that table lookups are safe in the deployed image, which runs from flash
with the instruction cache on.

## What it shows and what it does not

It shows that on this Cortex-M33, with the endpoint's compiled signing code running from SRAM, the secret-handling
part of ML-DSA-65 signing takes the same number of cycles, within one or two, for fixed and random messages, fixed and
random keys and hedged signing, and that the same instrument flags a planted branch of about 32 cycles in both halves of each run.

It does not show:

- Anything valid about the deployed secure image. That image runs from flash, with wait states, the instruction cache and
  TF-M's own library copies. The in-partition test (option B, below) ran but its gate is invalid.
- Anything about power or electromagnetic leakage.
- That the public parts are harmless. They are not judged, as in gate 2.
- Hedged signing with the true random source. The hedged run used generator bytes.
- Constant time in general. A pass is evidence at these classes and sample sizes, not a proof.

## Option B: the same campaign inside the secure partition

Label **L**, 21 December 2026. Gate **invalid**. The label of this page stays **core-level timing check**.

Option B ran the same timing campaign inside the real secure partition image. It used a purpose-built timing image of
the deployed TF-M secure image. The stock image ran 14,000 records. One deliberately leaky `branch` image ran 8,000
records.

- The planted leaks, the branch and the mask-dependent paths, were detected with very large t values.
- The clean stock runs and the A/A runs came out underpowered. The smallest difference they could detect was 27 to 60
  cycles, far above the 8-cycle target of the core-level check.
- By the validity rule above, the gate is therefore invalid. No clean in-partition null result is claimed, and nothing
  here says the deployed image is constant time.
- The secure slot was restored byte for byte from a backup afterwards, and the live gate passed 10 of 10 again.
