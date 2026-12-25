+++
title = "fwvex: a negative result on firmware vulnerability presence checks"
description = "fwvex tried to say, per vulnerability and per firmware image, whether the vulnerable function is linked in and whether the fix is present. It failed two pre-registered gates; the result is published as it is."
date = '2026-12-24T09:00:00+01:00'
draft = false
weight = 30

[params]
  project = true
  platform = "Python (standard library, readelf, git)"
  status = "Parked: stopped after a failed gate; the static presence checks ship as a feature of memviz"
  problem = "A vulnerability advisory says a component is affected, but whether a given firmware image contains the vulnerable function, or the fix, depends on the build. A tool that answers per image could replace guessing."
  role = "Wrote the engine, the test protocol, the independent oracle and the gate write-ups."
  result = "Gate v1: 53 of 61 rows correct, NO-GO. Gate v2 (12 CVEs, 64 rows): 60 of 64 correct and 0 false-safe verdicts on the 28 affected rows, but one frozen floor failed (1 of 4), so the gate failed."
  hardware = "Builds for a Cortex-M3 emulation target (mps2/an385), gcc 14.3.1, no LTO, unstripped"
  tools = "Python, readelf, git, binutils (oracle)"
  action = "/resources/fwvex-explorer/"
  action_text = "Explore the architecture"
  toc = true
+++

## Code

The code and the gate files are public: [github.com/ismailalitech/fwvex](https://github.com/ismailalitech/fwvex).

## Result in two lines

- Gate v1: NO-GO, 53 of 61 rows correct.
- Gate v2 core: 60 of 64 rows correct, 0 false-safe verdicts on the 28 affected rows, but it failed the frozen floor (1 of 4), so the gate failed.

Source: the fwvex write-up of 24 December 2026.

Not related to Riskerx/fwvex, a CycloneDX/VEX tool for Zephyr, NCS and ESP-IDF builds created on 25 November 2026. This project works at function level and checks backport and fix presence.

## What it tries to do

For a Zephyr or MCUboot image (ELF, linker map and a pinned source tree), the tool reports for each CVE one of `component_absent`, `fixed`, `not_present`, `affected` or `inconclusive` with a reason. Evidence: git ancestry and patch-id of the fix commit, a guarded text match of the fix hunk inside the function, the symbol table, the linker map (is the object linked, was its section discarded) and DWARF (inlined instances). Output is OpenVEX 0.2.0 and CycloneDX 1.5 VEX.

It does not scan binaries for components, does not prove reachability, does not handle stripped or LTO images beyond "inconclusive", and has no binary signatures. A `not_present` verdict holds for one image build only. "Vulnerable function" means the function named in the fix hunk, not a proven root cause.

## The test

Two gates were fixed in writing before the engine run. Gate v1 took its truth from labels ("feature on means affected"), and its set then became the development set. Gate v2 added a mechanical selection rule for CVEs (date window, single fix commit, published seed, ranked reserve), truth from an independent binutils-based oracle that was frozen before the engine ran, and a pass rule with floors.

## Results

| Item | Gate v1 (development) | Gate v2 core | Gate v2 extended |
|---|---|---|---|
| Size | 20 CVEs, 61 rows | 12 CVEs, 64 rows | 15 CVEs, 75 rows |
| All rows exact | 53/61 (86.9 %) | 60/64 (93.8 %) | 71/75 (94.7 %) |
| False-safe | 6, all label errors | 0 of 28 affected rows | 0 of 32 |
| Floor "default app, function absent: not_present" | n/a | 1/4, needed 3/4: failed | 3/6: failed |

Outcome: v1 failed (NO-GO). After fixing the engine and the truth protocol, v2 was run once and also failed, on that one frozen floor. The rule written before the run said that this ends the study: no v3. The 60/64 figure looks good, but the floor was frozen, so it decided, and no row was relabelled or re-scored.

Bounds, one-sided 95 % Clopper-Pearson: 60/64 has a lower bound of 86.3 %; zero false-safe on 28 affected rows has an upper bound of 10.2 %. Rows cluster inside CVEs and are not independent. Because neither gate passed, these bounds describe a failed result on a biased sample, not a tool accuracy.

## Why it failed

- **v1:** labels. "Feature on means affected" is false when the object is unreferenced or its section was discarded; the engine's `not_present` agreed with the map. Seven labels were invalid, one of them my configuration error. Two engine faults were also found: a linked object with no function section was rejected as not_present, and edited backports were not recognised.
- **v2:** four wrong rows. Three are rows where the function is absent from the image but the engine answered `inconclusive (possible_inline)`, because inlining cannot be excluded when the object is linked and the function has no symbol. That is conservative (never false-safe) and it is exactly what the floor tests. The fourth is an edited backport: the truth is fixed, the engine said affected, because the guarded text match refused.

## Weaknesses of the protocol

- No review of the write-up by another person is recorded.
- The hashes for the harness, oracle and build check were written after the builds and the first oracle run, not before. The oracle was not edited after that run, but that is attested only by me.
- All timestamps are local and self-attested; nothing was anchored outside.
- Two amendments were written after the shortfall was known (28 candidates, 20 selected, 8 dropped at the oracle stage). The core set size was decided after seeing the pool.
- The set is biased toward projects that build cleanly in my harness; five candidates were dropped for link or configure failures and one for an invalid row.
- MCUboot has one CVE in the set: no accuracy claim for it.
- The two compiled-out cases were dropped, so that path was not tested on v2 data.
- Edited backports: three in the core. That is anecdote.
- The prior-art re-check was not repeated in the second week.

## What is claimed and what is not

Allowed: fwvex failed a pre-registered gate (v2 core, 60/64 rows, 12 CVEs, floor 1/4) on Zephyr net, library and subsystem code, with zero false-safe verdicts on 28 truth-affected rows (95 % upper bound about 10 %). Not allowed: any accuracy claim for MCUboot, stripped or LTO images, other toolchains or boards, drivers or real firmware, and any claim that it passed.

## What ships

The static presence checks (symbol, map and DWARF with reason codes) went into [memviz](/projects/microcontrollers/arm-cortex-m/memviz/) as the `presence` command, which is experimental there and failed two further blind tests. A relaxed class for "not in this image by map and DWARF, inlining not excluded" would need a new pre-registered study with new CVEs, hashes written before the builds, an external timestamp, at least five MCUboot CVEs and more edited backports. It would not be a v3 of this gate. The CVE-to-fix-commit-to-function dataset and the oracle are reusable. Only public advisories and upstream code were used.
