+++
title = "Power-cut tests (planned)"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "The method for cutting power during an image update, the outcome classes and the statistical limits. Planned, not yet done: there are no results."
weight = 60

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

**Status: planned, not yet done. No power-cut result exists, and nothing on this page is a result.**

## What the test is for

The update path swaps images with a revert. A power cut in the middle of a swap must leave the board in a state that boots a signed image or recovers on the next reset, and it must never boot an image that failed verification.

## Method (design)

- **Harness.** A script runs a campaign of cuts for each phase of an update. It writes one record per cut (phase, delay after the marker, outcome class, boot count, slot hashes) and a summary table.
- **Cutting power.** The ST-LINK of the board sits on a USB hub with per-port power switching, and the port is switched off and on from the PC. This removes board and debug power together. The power stays off for at least 1.5 s so the supply fully drops.
- **Trigger.** A cut is triggered from a marker line on the console plus a random delay (default window 0 to 300 ms), not at an exact cycle.
- **Rules.** Only the board port is cut, only during a planned test.

## Outcome classes

| Class | Meaning |
|---|---|
| A | old image boots; the update had not started |
| B | the update resumed and completed |
| C | the update was reverted |
| D | new image unconfirmed; reverts on the next reset |
| E | counter and image mismatch |
| F | no valid image |
| G | the running image's hash is not in the signed set: it should have been rejected, a security failure |

## Statistical limits

- The cut time has jitter of tens of milliseconds from the PC side, so a flash erase of 1.3 to 2.9 ms cannot be aimed at. Coverage of such windows is statistical.
- The results will be stated in the form "N cuts, 0 observed F or G, Wilson 95 % upper bound x", never as "power-fail safe".
- The planned size is at least 300 cuts per phase (design).

## What exists today (host test only)

The harness was tested against a software simulator of a swap-with-scratch bootloader: 500 cuts with the correct model gave 0 F and 0 G; a deliberately buggy model that boots an unverified mixed slot produced class G in 139 of 500 cuts. This shows that the harness logic can detect the failure it is meant to detect. It says nothing about the real bootloader. The adapter for the real board is a stub.
