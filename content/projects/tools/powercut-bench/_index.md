+++
title = "powercut-bench: a power-cut test bench for firmware updates"
description = "A stdlib-only Python tool that cuts power or resets a board at chosen points of a firmware update and classifies what boots afterwards. The cut method is recorded in every result, because a probe reset is not power loss."
date = '2026-12-24T09:00:00+01:00'
draft = true
weight = 20

[params]
  project = true
  platform = "Python (standard library only)"
  status = "Fake-flash backend working; probe-reset methods run on one STM32H5 board (two sessions, 9 and 16 cuts); hub method tested against stubs only"
  problem = "A bootloader that swaps images has to survive a power loss in the middle of the swap. Most tests either never cut power or reset the chip through the debug probe, which resets the core and its on-chip peripherals but does not remove power, so it tests something else."
  role = "Designed and wrote the tool, its safety interlocks and the reports."
  result = "Every cut is classified as recovered, rolled_back, bricked or not_classified, and carries its cut method, so results from different methods are never mixed."
  hardware = "A development board with a debug probe on a USB hub that switches power per port (hub method)"
  tools = "Python 3, uhubctl, a flash programmer CLI, optionally pyOCD"
  toc = true
+++

## Problem

A swap-with-revert bootloader erases and rewrites flash while it moves an image. If the power goes away in the middle, the next boot has to find a signed image or finish the work. The test needs cuts at chosen points, a record of what happened, and a limit on the flash wear the test itself causes.

## Method labels

Each cut record names how the cut was made. The label decides what the result means.

| Label | What happens | What it shows |
|---|---|---|
| `hub_power` | The one hub port that carries the board's debug probe is switched off and on. | True power loss. The cut time is sampled in time windows and does not hit a chosen flash operation, so coverage is statistical. |
| `probe_reset` | The debug probe resets the chip at a marker plus a delay. | A warm reset only. The probe resets the core and the on-chip peripherals, but the supply rails stay up, so it tests reset-time recovery and is not power loss. |
| `probe_reset_fast` | A persistent probe session writes one reset request with no tool call in between. | Also a reset only, with finer timing than the first. |

A `mosfet` method (a switch in the supply line) is not written.

## What is in the tool

- A command-line tool with validate, run, report, compare and CSV export, a JSON campaign file, and a single-file HTML report with no external assets and no scripts.
- A fake-flash backend with a toy A/B bootloader and three modes (strict, erase_old_first, weak_check) that exercise all four classes, and a real-board backend for one chip family.
- Classes: `recovered` (boots the new image), `rolled_back` (boots the old one), `bricked` (boots nothing), `not_classified` (matches neither hash; needs a person). A cut that lands after the swap, or whose marker never appears, is labelled as such.
- Per cut: cut method, position in the update, flash dump hash, decoded bootloader state, the console evidence after the cut, the booted image and the erase count charged.

## Safety design

- **Wear ledger.** An append-only ledger charges the estimated erases before every write and every cut and refuses to continue past its cap (hard ceiling 3,000 total erases). The erase model is a conservative estimate, not a measurement.
- **Two switches for hardware.** Hardware runs need a command-line flag and an armed flag in the campaign file. A dry run executes nothing.
- **Probe and hub.** Exactly one probe is selected and its serial is never logged. The hub port is matched by USB ID before every cut, only that port is switched, and power is restored in a `finally` and on SIGTERM, SIGHUP and Ctrl-C. A killed process or a PC crash can still leave the port off.
- **Option bytes.** A pinned baseline is checked before staging and between cuts, never right before a timed cut, and the tool never writes option bytes.
- **Writes.** Only inside address ranges the campaign allows, raw images with hashes verified first.
- **Aborts** at the first bricked result, on any "Unexpected value" or panic line, or after three link failures.
- **Console.** An allow-list: address, network and serial lines are dropped and long hex runs are redacted.

## Limits

- A probe reset is not power loss.
- Hub cuts have a PC-side latency, measured around the command; the rail decay at the board is slower and not measured.
- The first real-board session showed a floor of about 167 ms for the programmer-CLI reset, and all 9 cuts landed after the swap; that is why the fast probe method exists. The swap duration measured in that session is not trusted, because the console reader could deliver lines up to 200 ms late.
- The second session used the fast method: 16 cuts, 16 `recovered`. The next boot showed 10 of them before the swap and 6 inside it (a resumed swap). These are resets, not power loss, and 6 cuts are too few for a rate claim.
- The hub method of this tool has not been run on a board.
- The register map for the flash operation-status and ECC flags was checked in documents, and no set flag has been seen on hardware yet. The flags are read after power is back and may already be cleared, so they are best effort.
- Results from the fake-flash model say nothing about a real bootloader.
- The rule that recognises a resumed swap comes from the MCUboot source; on hardware it has matched only the 6 cuts above.
- Replay status: the importer for earlier logs works and reports ambiguity instead of guessing. The phase labeller is experimental. The blind replay run FAILED 0/60 (24 Dec 2026); a second round is pending.
- Not in version 1: the supply-switch method, an editor extension, other emulators.

The tool grew out of the [post-quantum boot study](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/), whose campaign used its own separate harness and has its own results.
