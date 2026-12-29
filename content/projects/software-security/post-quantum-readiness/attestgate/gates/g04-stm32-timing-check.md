+++
title = "Timing check on the STM32H573 core"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "The gate 2 method on a Cortex-M33: 13 pre-registered runs of 1000 ML-DSA-65 signatures in the Secure state. The gate is valid, the stock build passes and the planted branch is flagged. It is a core-level check. A first attempt inside the TF-M secure partition (option B) was invalid: the hedged run and the A/A runs were underpowered, and four stock runs were flagged. A second, pre-registered attempt (option B2) with the instruction cache invalidated before each measured window gave a valid gate and a stock pass. That is an in-partition timing check, with limits stated on the page."
weight = 25
+++

Evidence level: **L**, measured on the STM32H573I-DK on 21 December 2026. Label: **core-level timing check** for the first campaign on this page. The code
ran from secure SRAM with TF-M halted, so it is not a measurement inside the TF-M partition. Two later campaigns, described at the end of this page, ran inside the partition. Option B did not give a valid gate. Option B2 did, and its label is **in-partition timing check**.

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

> **Correction, 29 December 2026.** The option B section said that the clean stock runs came out underpowered and that mask-dependent leaks had been planted and detected. Both statements were wrong. Four of the five stock test runs were flagged, and the only planted leak was the branch. The verdict, an invalid gate, does not change. Two smaller points are corrected as well: option B2 ran in a timing build, not in the deployed image file, and its extra gate script has more rules than the three that were named. See [the list of corrections](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#corrections-of-29-december-2026).

It does not show:

- Anything valid about the deployed secure image. That image runs from flash, with wait states, the instruction cache and
  TF-M's own library copies. The in-partition test (option B2, below) ran in a timing build of
  that image, not in the deployed file itself, and holds only under the condition stated there.
- Anything about power or electromagnetic leakage.
- That the public parts are harmless. They are not judged, as in gate 2.
- Hedged signing with the true random source. The hedged run used generator bytes.
- Constant time in general. A pass is evidence at these classes and sample sizes, not a proof.

## Option B: the same campaign inside the secure partition

Label **L**, 21 December 2026. Gate **invalid**. The label of this page stays **core-level timing check**.

Option B ran the same timing campaign inside the real secure partition image. It used a purpose-built timing image of
the deployed TF-M secure image. The stock image ran 14,000 records. One deliberately leaky `branch` image ran 8,000
records.

- The planted branch was flagged in both of its runs. It was the only planted leak. `pre_s`, where the plant cannot act,
  was flagged in these runs too, so the harness effect described below was present there as well.
- Four of the five stock test runs were also flagged as a leak: the two with fixed against random keys (max abs t 1188
  and 1212 on `fin_s`) and the two with fixed against random messages (689 and 654). In a valid gate that would have been a fail.
- The fifth stock test run (hedged signing) and the four A/A runs were not flagged, but they were underpowered. The
  smallest difference they could detect was 27 to 29 cycles on `pre_s` and 56 to 62 cycles on `fin_s`, far above the 8-cycle target of the
  core-level check.
- A later analysis of the same data put the four stock flags down to fixed offsets of 7 and 11 cycles. They come from the
  instruction-cache state that the harness leaves, which differed between the two classes. This is an analysis and not a
  controlled test. Option B2 removes that state.
- By the validity rule above, the underpowered stock run makes the gate invalid. No clean in-partition null result is claimed, and nothing
  here says the deployed image is constant time.
- The secure slot was restored byte for byte from a backup afterwards, and the live gate passed 10 of 10 again.

## Option B2: a pre-registered second attempt in the secure partition

Label **L**, 21 December 2026. Gate **valid**, stock verdict **pass**. Label: **in-partition timing check**.

**Diagnosis of option B.** The spread was not random noise. It came from a few fixed instruction-cache states left by code that ran just before each measured window. `pre_s` had two values 356 cycles apart, and `fin_s` took a few values after rejected attempts. On top of that, harness cache state gave a constant offset of 7 to 11 cycles between the fixed input and the random inputs.

**What changed.** The plan, called PREREG-B2, was frozen with a checksum before any board step. Only the harness firmware changed. The instruction cache is invalidated right before each measured window starts, outside the window, and both classes sign from one message buffer. The ML-DSA code, the seeds, n = 2000 per run and the run order are unchanged. The frozen statistics script is unchanged. A small extra gate script adds rules, all fixed in the plan: the minimum detectable difference is at most 3 cycles, the planted leak must be detected on `fin_s`, the invalidation error counter must be 0, the cache control register must hold the expected value, and at most 1 percent of the records may be excluded.

**Board run.** It ran in the real secure partition, in a purpose-built timing image (the harness and an instrumented copy of the signing code). Only the secure slot was written, after a backup, and it was restored byte for byte afterwards. The live COSE gate then passed 10 of 10.

| Build | Result |
|---|---|
| Stock, 13,944 analysed records | `pre_s` 36,665 and `fin_s` 2,939,272 cycles in every record, both classes and every mode. Standard deviation 0, minimum detectable difference 0, all abs t 0. Gate valid, verdict pass |
| Planted branch (24 cycles), two runs | Flagged on `fin_s` only, abs t 31.0 and 30.8 |
| A/A runs on the branch build | Pass |

**What it does not show.**

- Each measured window starts from an invalidated instruction cache. Cache-state effects carried in from earlier code are excluded by design, so this test says nothing about cache-state timing channels across calls.
- It covers the ML-DSA signing secret-dependent windows on one board, with one build and fixed seeds.
- It is not a full side-channel evaluation. There was no power or electromagnetic measurement.
- With zero variance the test can only fail by a shift. The planted leak shows that it can detect one.
