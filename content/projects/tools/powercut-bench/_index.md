+++
title = "powercut-bench: a power-cut test bench for firmware updates"
description = "A stdlib-only Python tool that cuts power or resets a board at chosen points of a firmware update and classifies what boots afterwards. The cut method is recorded in every result, because a probe reset is not power loss."
date = '2026-12-24T09:00:00+01:00'
draft = true
weight = 20

[params]
  project = true
  platform = "Python (standard library only)"
  status = "Fake-flash backend working; probe-reset methods run on one STM32H5 board (two sessions, 9 and 16 cuts); hub method tested against stubs only and on hold; replay is an importer, its phase labeller failed two blind runs"
  problem = "A bootloader that swaps images has to survive a power loss in the middle of the swap. Most tests either never cut power or reset the chip through the debug probe, which resets the core and its on-chip peripherals but does not remove power, so it tests something else."
  role = "Designed and wrote the tool, its safety interlocks and the reports."
  result = "Every cut is classified as recovered, rolled_back, bricked or not_classified, and carries its cut method, so results from different methods are never mixed."
  hardware = "A development board with a debug probe on a USB hub that switches power per port (hub method)"
  tools = "Python 3, uhubctl, a flash programmer CLI, optionally pyOCD"
  toc = true
+++

## Problem

A swap-with-revert bootloader erases and rewrites flash while it moves an image. If the power goes away in the middle, the next boot has to find a signed image or finish the work. The test needs cuts at chosen points, a record of what happened, and a limit on the flash wear the test itself causes.

Source for this page: the tool's README, its review notes and the run folders of the bench project (relative description: powercut-bench/README.md, REVIEW-opus-1 to 4, runs/). Nothing here is a claim about power loss: no run of this tool so far cut the power.

## Method labels

Each cut record names how the cut was made. The label decides what the result means. Results with different labels are never added together.

| Label | What happens | Status | What it shows |
|---|---|---|---|
| `simulation` (fake flash) | A toy A/B bootloader in software, with three modes (strict, erase_old_first, weak_check). Cuts are applied to a flash model, and an importer reads logs recorded elsewhere. | Working | Only that the tool runs and tells the four classes apart. Says nothing about a real bootloader. |
| `probe_reset` | The programmer CLI resets the chip at a marker line plus a delay. | Run on one board, 9 cuts | A warm reset only. The supply stays on. The CLI call has a floor of about 167 ms, so all 9 cuts landed after the swap. |
| `probe_reset_fast` | A persistent pyOCD session writes one reset request (SYSRESETREQ) with no tool call in between. | Run on the same board, 16 cuts | Also a warm reset, with finer timing. |
| `hub_power` | The one hub port that carries the board's debug probe is switched off and on. | **NO-GO** until the rail decay is measured | The only method that would be power loss. Never run on a board. |

A `mosfet` method (a switch in the supply line) is not written.

Why `hub_power` is on hold, from the fourth review notes:

- The delay between the hub OFF command and the supply rail dropping has never been measured. If it is near the 167 ms floor seen with the programmer CLI, every cut lands after the swap, and this method records no landing label that would show it.
- It has not been shown that the board has no second power source, or that the hub really switches that single port.
- `forbidden_ports` is empty in the campaign file.
- The 23-cut campaign does not fit the wear cap after the fast run (663 worst-case erases needed; 750 were left before that run, 13 of 1,200 after it).

## Spare-board run

The second session used `probe_reset_fast` on a spare development board.

| Item | Value |
|---|---|
| Cuts | 16 |
| Recovered (new image boots) | 16 of 16 |
| Next boot showed the cut before the swap | 10 |
| Next boot showed a resumed swap (cut inside the swap) | 6 |
| Cut method | probe reset, not power loss |

That run did not store the console lines after each cut, so these before and inside labels cannot be checked again from its log. Six inside-swap cuts are too few for a rate, and the rule that recognises a resumed swap comes from the MCUboot source and has matched only these 6 cuts on hardware. The earlier session (9 cuts, `probe_reset`) landed every cut after the swap. All 9 are recorded as `rolled_back` (the test swap had finished and the next boot reverted it), and the run then stopped at a delay beyond the calibrated maximum. That is why the fast method was added. Source: runs/h5-first and runs/h5-fast1, and the README section on `probe_reset_fast`.

## What is in the tool

- A command-line tool with validate, run, report, compare and CSV export, a JSON campaign file, and a single-file HTML report with no external assets and no scripts.
- A fake-flash backend and a real-board backend for one chip family (STM32H5).
- Classes: `recovered` (boots the new image), `rolled_back` (boots the old one), `bricked` (boots nothing), `not_classified` (matches neither hash; needs a person). A cut that lands after the swap, or whose marker never appears, is labelled as such.
- Per cut: cut method, position in the update, flash dump hash, decoded bootloader state, the console evidence after the cut, the booted image and the erase count charged.
- Report schema 2 keeps the allow-listed console lines of each cut (at most 60 lines of 200 characters), so a later reader can check a label against the log.

## Replay

`replay` reads recorded cuts (this tool's runs and an earlier hub-power campaign log) and reports cut position, twin ambiguity and an evidence class (`ambiguous`, `unknown`, `unconfirmed`). It never talks to hardware. It is an importer plus an ambiguity reporter.

The phase labeller (before swap, inside swap, after swap, revert) is experimental. Its labels are hidden by default and shown only with `--experimental-phase-labels`, and then every line carries `EXPERIMENTAL, NOT VALIDATED (blind runs FAILED)`. The reason is in the next table.

| Blind round | Known phases correct | Gate | Result |
|---|---|---|---|
| Independent set 1 (120 traces) | 0 of 60 | 54 of 60 | FAILED |
| Independent set 2 (120 traces) | 26 of 60 | 54 of 60 | FAILED, final |

Source: runs/blind-120/VERDICT.md and runs/blind-120b/VERDICT.md. Both sets are synthetic and were written by agents, not taken from hardware. No further round is planned, and no accuracy claim is made for phase labels. On the recorded cuts, replay asserts no phase: 10 ambiguous and 6 unconfirmed for the 16-cut run, 9 ambiguous for the 9-cut run.

## Label lint

A separate small checker, `label_lint`, reads a report and fails when a method label is raised above the recorded one, when counts from different methods are added, when "power loss" sits next to a method that is not a hub cut, or when a mid-swap result is claimed for a board whose cuts were never confirmed inside the swap. On its second acceptance review it rejected 20 of 20 seeded label upgrades with 0 false alarms on 12 recorded rows. It is not a safety net. In probes the reviewer wrote after reading the code, 8 of 12 upgrades still passed (for example, a table with both a Label and a Method column is only checked on the first), and 4 of 5 honest sentences were flagged by mistake. Source: label_lint README and REVIEW2.md.

## Safety design

- **Wear ledger.** An append-only ledger charges the estimated erases before every write and every cut and refuses to continue past its cap.
- **Caps.** The hard ceiling is 3,000 total erases. The spare board has an owner-set cap of 1,200 (a sacrificial board). A run, and a dry run, refuse at the start if cuts times charge plus setup and calibration exceed the cap.
- **Charged estimates.** The charge per cut is a conservative estimate, not a measurement. For the 3-sector test image one swap is 16 erases and staging is 9, so a cut is charged 9 + 2 x 16 = 41 in restage mode. In ping-pong mode (one slot trailer written to re-arm a permanent swap) it is charged 26. A deleted or emptied ledger refuses, and a new ledger needs an explicit flag and the owner's go.
- **Two switches for hardware.** Hardware runs need a command-line flag and an armed flag in the campaign file. A dry run executes nothing.
- **Probe and hub.** Exactly one probe is selected and its serial is never logged. The hub port is matched by USB ID before every cut, only that port is switched, and power is restored in a `finally` and on SIGTERM, SIGHUP and Ctrl-C. A killed process or a PC crash can still leave the port off.
- **Option bytes.** A pinned baseline is checked before staging, between cuts and after the last cut, never right before a timed cut. The tool never writes option bytes.
- **Writes.** Only inside address ranges the campaign allows, sector-aligned and inside user flash, with raw images whose hashes are verified first.
- **Aborts** at the first bricked result, on any "Unexpected value" or panic line, or after three link failures.
- **Console.** An allow-list: address, network and serial lines are dropped and long hex runs are redacted.

## Known limits

- A probe reset is not power loss.
- Hub cuts have a PC-side latency, measured around the command; the rail decay at the board is slower and not measured.
- The swap duration of the earlier session is not trusted: the console reader could deliver lines up to 200 ms late. It was changed afterwards, and the calibration has to be repeated before an earlier timing is used.
- Timestamps of console lines are arrival times on the PC, an estimate.
- The register map for the flash operation-status and ECC flags was checked in documents, and no set flag has been seen on hardware. The flags are read after power is back and may already be cleared, so they are best effort.
- Results from the fake-flash model say nothing about a real bootloader.
- Torn-program cuts in the fake model apply the leading half of an operation. That is a boundary test, not a physical model.
- Each chip family needs its own flash description.
- The held-out check of the replay rules is synthetic and has the same author as the rules.
- Not in version 1: the supply-switch method, an editor extension, other emulators.

The tool grew out of the [post-quantum boot study](/projects/microcontrollers/arm-cortex-m/pq-secure-boot/power-cut/p06-power-cut-tests-planned/), whose campaign used its own separate harness and has its own results.
