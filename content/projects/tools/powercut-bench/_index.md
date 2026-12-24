+++
title = "powercut-bench: a power-cut test bench for firmware updates"
description = "A stdlib-only Python tool that cuts power or resets a board at chosen points of a firmware update and classifies what boots afterwards. The cut method is recorded in every result, because a probe reset is not power loss."
date = '2026-12-24T09:00:00+01:00'
draft = true
weight = 20

[params]
  project = true
  platform = "Python (standard library only)"
  status = "Fake-flash backend working; board backend used in a first campaign on one STM32H5 board, rest tested against stubs"
  problem = "A bootloader that swaps images has to survive a power loss in the middle of the swap. Most tests either never cut power or reset the chip through the debug probe, which leaves rails and peripherals up and tests something else."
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
| `probe_reset` | The debug probe resets the chip at a marker plus a delay. | A reset only. Rails and peripherals stay up, so it tests reset-time recovery and is not power loss. |
| `probe_reset_fast` | A persistent probe session writes one reset request with no tool call in between. | Also a reset only, with finer timing than the first. |

A `mosfet` method (a switch in the supply line) is not written.

## What is in the tool

- A command-line tool with validate, run, report, compare and CSV export, a JSON campaign file, and a single-file HTML report with no external assets and no scripts.
- A fake-flash backend with a toy A/B bootloader and three modes (strict, erase_old_first, weak_check) that exercise all four classes, and a real-board backend for one chip family.
- Classes: `recovered` (boots the new image), `rolled_back` (boots the old one), `bricked` (boots nothing), `not_classified` (matches neither hash; needs a person).
- Per cut: cut method, position in the update, flash dump hash, decoded bootloader state, the console evidence after the cut, the booted image and the erase count charged.

## Safety design

- **Wear ledger.** An append-only ledger charges the estimated erases before every write and every cut and refuses to continue past its cap (hard ceiling 3,000 total erases). The erase model is a conservative estimate, not a measurement.
- **Two switches for hardware.** Hardware runs need a command-line flag and an armed flag in the campaign file. A dry run executes nothing.
- **Probe and hub.** Exactly one probe is selected and its serial is never logged. The hub port is matched by USB ID before every cut, only that port is switched, and power is restored in a `finally` and on signals.
- **Option bytes.** A pinned baseline is checked before staging and between cuts, never right before a timed cut, and the tool never writes option bytes.
- **Writes.** Only inside address ranges the campaign allows, raw images with hashes verified first.
- **Aborts** at the first bricked result, on any "Unexpected value" or panic line, or after three link failures.
- **Console.** An allow-list: address, network and serial lines are dropped and long hex runs are redacted.

## Limits

- A probe reset is not power loss.
- Hub cuts have a PC-side latency, measured around the command; the rail decay at the board is slower and not measured.
- The first real-board sessions showed a floor of about 167 ms for the programmer-CLI reset, so every cut landed after a swap of a few hundred ms; that is why the fast probe method exists.
- The flash register map for OPSR and ECC flags is unverified, so those fields stay null.
- Results from the fake-flash model say nothing about a real bootloader.
- The log line that tells a mid-swap resume from a restart was not known at the time of writing; those cuts may be labelled as restarts until a real console log sets the pattern.
- Not in version 1: the supply-switch method, an editor extension, other emulators.

The tool is used by the [post-quantum boot study](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/) for its own campaign, which has its own adapter and its own results.
