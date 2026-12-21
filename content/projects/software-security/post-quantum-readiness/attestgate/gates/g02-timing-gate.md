+++
title = "Gate 2: the timing gate"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "A pre-registered test of ML-DSA-65 signing on the soft core: the secret part is cycle-exact in 2800 signatures, a planted leak is flagged 2 of 2 times, and a harness bug was caught before any data."
weight = 20
+++

Evidence level: **L**. Measured on the Nexys 4 on 21 December 2026, firmware in RAM, the flash not written.

## Not new

The method is a pre-registered dudect-style test on a cycle counter with a planted positive control and an A/A negative
control. It follows *Phantom Timing Leaks on Cortex-M4* (ePrint 2026/2744) and dudect (Reparaz, Balasch, Verbauwhede,
2017). The only addition here is the target, ML-DSA-65 signing (mldsa-native v2.0.0) on an FPGA soft core, and the
separation of the time that varies by design.

## Setup

Bitstream variant C (stock NEORV32 v1.13.9, 100 MHz, no caches, fast multiplier and shifter), loaded into SRAM only. The
firmware is a private copy of the prover with the signing hooks added and is uploaded to RAM through the stock
bootloader. Nothing was written to the flash. The 100 MHz build did not close timing (see the limits). Every 25th
signature was verified on the board. At the end the board was put back to the prover image.

## Why a naive test fails

ML-DSA signing repeats a rejection loop. The number of attempts, which check rejects an attempt, the sampling of the
public matrix, the challenge polynomial and the hint packing all vary, and they depend only on public data. A
fixed-versus-random test on the total time therefore fails by construction. On the stock build it gave |t| of about 12
in every message and key run, because with deterministic signing the fixed message always needs one attempt.

The firmware uses the library's own observe-only hooks to time each attempt and wraps the four calls that depend only
on public data. Per signature it reports `pre_s` (from the call to the first attempt, minus public routines) and
`fin_s` (the accepted attempt, minus public routines). These two are gated. The attempt count and the public parts are
reported but not gated.

![Bar chart of the largest absolute t-value for 11 runs. The stock runs and the A/A runs stay at or below 2.0, below the threshold of 4.5, and the two planted-leak runs reach 14.1 and 14.6](/attestgate/timing-t.svg)

## Pre-registration

The plan (classes, run list, statistics, rules) was written before any data and fixed by a checksum. The checksum was recorded
locally, not deposited with a third party, so the date of the plan rests on the author's word. The analysis
refuses to run if it changed. Classes: fixed against random message (M), fixed against random key (K), random against
random (N, the A/A control) and fixed against random message with hedged signing (H), drawn per sample by an on-board
generator. 400 signatures per run. A run is flagged if the largest |t| (uncropped and at five percentile crops)
exceeds 4.5 or a Kolmogorov-Smirnov or Mann-Whitney test gives p below 1e-5 on `pre_s` or `fin_s`. The gate is valid
only if both planted-leak runs are flagged and all four A/A runs pass.

## Results

| Run | Build | Max t, `fin_s` | Flag |
|---|---|---|---|
| M1, M2 (message) | stock | 0, 0 | pass |
| K1, K2 (key) | stock | 0, 0 | pass |
| H1 (hedged) | stock | 0 | pass |
| N1, N2 (A/A) | stock | 0, 0 | pass |
| P1, P2 (planted leak) | leak | 14.1, 14.6 | flagged both |
| PN1, PN2 (A/A on leak build) | leak | 2.0, 0.6 | pass |

- Stock build: `pre_s` was 241,476 and `fin_s` 16,359,731 cycles in every one of the 2800 stock signatures, over all
  keys, messages and both signing modes. Zero variance, so t = 0 by the registered rule. 176 of 176 on-board
  verifications passed.
- The planted leak is a loop of 0 to 15 iterations at 28 to 39 cycles each inside an attempt of 16.3 million cycles.
  Flagged both times (KS p about 1e-37). A single batch of 100 often stays below 4.5, so about 400 samples are needed.
- Attempt count, not gated: mean 5.10 over 1593 signatures (FIPS 204 expects 5.1). A chi-square test against the
  geometric distribution gives p = 0.11, and the count is independent of message and key. A signature takes from 33.5
  million cycles (one attempt) up to about 1043 million (36 attempts), 0.33 to 10.4 s at 100 MHz.

![Two scatter plots of 2800 stock signatures: total cycles rise with the number of attempts, while the gated secret-dependent part stays at 16.36 million cycles](/attestgate/cycles-retries.svg)

## A harness bug caught before the data

Two smoke captures of 10 samples, excluded from the results, exposed two bugs in the measurement firmware, not in
ML-DSA. The on-board verification ran before the line was printed, so its public-matrix sampling was added to a public
timer. And the attempt hook contained a branch on the attempt number inside the timed window, which added a constant
36 cycles to multi-attempt signatures. That difference would have looked like a fixed-versus-random leak. It is the
kind of phantom leak that ePrint 2026/2744 warns about. Both were fixed, the hook is branch-free (checked in the
disassembly), a third capture confirmed it, and then the pre-registered runs started. The plan was not changed.

## What the gate can and cannot say

It can say that on this core, bitstream and compiled image the secret-handling work of signing takes the same number
of cycles for every message, key and mode tested, and that the instrument sees a 28-cycle-granular secret-dependent
loop in 16 million cycles with 400 samples.

It cannot say:

- Anything about power or electromagnetic leakage, other cores, caches or flash wait states, the RW612, an STM32
  target, other compiler flags or another bitstream (a slow shifter would add data-dependent latency). The same method
  ran later as a [core-level check on the STM32H573](/projects/software-security/post-quantum-readiness/attestgate/gates/g04-stm32-timing-check/). A later in-partition
  check (option B2) is described on that page, with its limits.
- That the by-design variable parts are harmless. The split relies on the declassification points in mldsa-native, which
  the gate takes as correct.
- That rejected attempts are constant. They are not gated.
- Anything about structured inputs. The classes are fixed against uniform random, and the planted leak is synthetic.
- Constant time in general. A pass is evidence at these sample sizes, not a proof. Because the stock data has zero
  variance, "pass" means no cycle of difference in 2800 signatures.
