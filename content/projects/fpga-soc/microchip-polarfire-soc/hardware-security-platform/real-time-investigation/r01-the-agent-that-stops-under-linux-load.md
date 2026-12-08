+++
title = "The real-time agent that stops under Linux load: a log"
date = '2026-12-08T00:00:00+01:00'
draft = false
description = "A dated record of the measurements on the fourth U54 core: three sessions, what each returned, the hypotheses, and what each result ruled out. Interrupt latency is not measured and the cause of the stops is open."
weight = 10

[params]
  status = "Open"
+++

The fourth U54 core runs a bare-metal measurement agent beside Linux. Linux talks to it over RPMsg. The agent was meant
to give two things: the period jitter of a timer on that core, and the latency from a monitor event in the fabric to
the interrupt handler, each with Linux idle and with Linux loading the fabric.

**State on 8 December 2026: open.** The only usable figures are idle period jitter. Interrupt latency is not measured.
Under Linux load the agent stops answering, and I do not know why. This page records what was tried, in order, so that
the next step starts from what is already ruled out. It states no latency, no jitter under load and no worst case.

An interrupt-latency run needs events, so Linux reports software events to the monitor at 100 per second during it.
The script holds two such cells per round and they are the same; the planned variant with firewall traffic on top has
not run. That is why the tables below count six interrupt runs per session.

How a session runs is on
[the method page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/method/m01-how-each-number-was-measured/).
In every session the SD card got its normal image back afterwards, checked by read-back.

## 7 December, morning: silent after the start command

Design version 3. First run of the agent on the board.

- **Seen.** The agent boots, prints its ready line, and answers the capability request: 600 cycles per microsecond.
  After any start command, for either measurement, it sends the answer to the start and then nothing: every later
  poll times out until a reboot. Linux is unaffected.
- **Tried.** A debug build showed that the timer interrupt itself works: 2,000 activations, 1,993 samples counted on
  the core's console, no trap reported.
- **Found and fixed, but not the cause.** The RPMsg platform layer re-enabled interrupts inside an interrupt handler,
  and the trap entry does not save what a nested trap needs. I patched my copy so that the enable and disable pair
  does nothing inside a handler. The silence stayed, also for the interrupt-latency measurement, which uses no timer.
- **Also not the cause.** Unknown traps used to spin silently. They now print their cause first. Nothing is printed
  when the agent goes silent.
- **Next suspect.** The console print of the start line, the longest print in the firmware.

Source: `PROGRESS.md` and the console log of the fourth core under `results/board/`.

## 7 December, midday: the core is not hung

Three more write-and-reboot cycles with two firmware versions, the budget set for this.

- **Start print removed, heartbeat added to the poll answer.** Still no answer after the start. The print was not the
  cause.
- **Markers on the console at each message received and each answer sent.** After the start, the core receives every
  poll and executes the send. On the Linux side the interrupt counter of the inter-core channel goes up by one per
  poll (397 to 400), and still nothing can be read from the RPMsg device.
- **Ruled out.** A hung or trapped core. The answers are sent and do not arrive.

## 7 December, afternoon: reading the log again

No board access. I read the console log of the third firmware from the start instead of from the end.

- **Correction.** The core was not silent after the start. It answered about 130 polls, 50 ms apart, about 6.5 s.
  The exchange stopped at 132 messages in total, in both directions. My earlier statement came from one error trace
  at the end of the polling loop.
- **Hypotheses.** H1, a message count: the transport is configured with 256 buffers, 128 per direction, and a buffer
  that is not returned would run out at about that count. H2, time: something stops about 6.5 s after the start.
  H3, the core stuck after its last send.
- **Test that separates them.** A storm of 300 requests back to back with no start command. Under H1 it stops near
  130. I added it to the client, with a longer poll interval, and made it the gate of the measurement script.

Source: `docs/hart4-silence-analysis.md`.

## 7 December, evening: session 1

Design version 4, the firmware with the markers. `results/board/hsprt-r1/`.

| Cell | Runs that returned | What they returned |
|---|---|---|
| Storm of 300 | 1 of 1 | 300 answered |
| Period jitter, idle | 1 of 3 | 2,000 samples, largest deviation 1.40 µs |
| Period jitter, load | 0 of 3 | poll timeouts |
| Interrupt latency | 3 of 6 | 0 samples; the handler was entered once |

- **Ruled out.** H1. 300 messages pass, so there is no limit near 132.
- **New.** The stops are not tied to the start command either: one idle run completed. And the interrupt cells that
  return have counted one handler entry and no sample.

## 7 December, late evening: session 2

The same firmware. The client now polls every 5 s instead of every 0.5 s. `results/board/hsprt-r2/`.

| Cell | Runs that returned | What they returned |
|---|---|---|
| Storm of 300 | 1 of 1 | 300 answered |
| Period jitter, idle | 3 of 3 | 2,000 samples each, largest deviation 1.01, 1.27 and 3.59 µs |
| Period jitter, load | 3 of 3 | 2,000 samples each, invalid: see below |
| Interrupt latency | 2 of 6 | 0 samples; the handler was entered once |

- **The load runs are not a result.** In each of the three, exactly one activation came about one whole period late.
  The period is 1 ms, and the agent counted one missed period in each run. The same size three times looks like one
  fixed stall and not like contention, so I treat these runs as showing a defect in the measurement and quote no
  jitter under load from them.
- **Fewer polls, more runs complete.** With a tenth of the polls, all six jitter runs finished. That fits a fault
  that needs traffic between Linux and the core to show.

## 8 December, early: reading the source

No board access. `docs/hart4-irq-outlier-findings.md`.

- **Why one handler entry and no sample.** The handler records a sample only if the monitor's event queue has a valid
  head record; it counts its entry in any case. So the one interrupt found an empty queue. Hypothesis A: the
  interrupt was an old pending bit from events before the start, or an alert bit holding the line, which the handler
  never clears.
- **Why one late period.** Hypothesis B: the agent prints a marker on its console after every message. At 115,200 baud
  that is 0.5 to 0.7 ms of blocking output. If the timer interrupt waits behind it, one activation is late by about
  that much.
- **Next firmware.** Clear the monitor's pending bits, alert bits and queue at the start, and switch the per-message
  prints off.

## 8 December, morning: session 3

Design version 4, firmware with both changes. `results/board/hsprt/`.

| Cell | Runs that returned | What they returned |
|---|---|---|
| Storm of 300 | 1 of 1 | 300 answered |
| Period jitter, idle | 2 of 3 | 2,000 samples each, largest deviation 3.14 and 1.01 µs |
| Period jitter, load | 0 of 3 | poll timeouts, no trap printed |
| Interrupt latency | 1 of 6 | 0 samples; the handler was entered once |

- **Ruled out.** Hypothesis A: with the bits and the queue cleared at the start, the interrupt cells are unchanged.
- **Ruled out as the cause of the stops.** Hypothesis B. Removing the prints did not help: the load runs went from
  three of three finishing to none. The prints had been slowing the main loop down, and without them the fault shows
  more often. That points to a race that depends on timing, not to a missing clear. Whether the print explains the one
  late period cannot be said, because no load run finished without it.
- **Review of the interrupt path.** The flag that marks an external interrupt in service is set after the claim and
  cleared before the completion, interrupts are off inside a trap, and the patched enable and disable pair is skipped
  inside a handler. I found no nesting error.

Record: [the summary of this session](/hsp/evidence/hsprt-8dec-summary.txt) (board). Each line is a result file, then
samples, smallest and largest deviation in nanoseconds, or "no result".

## 8 December, midday: session 4, running

A diagnostic session with a changed firmware, which also dumps the monitor and firewall registers from Linux after a
stop, is running as this page is written. Its result files are incomplete and nothing from it is included here. This
log will be updated when it is saved.

## What the data says so far

- Over the three sessions, 6 of 9 idle jitter runs completed. Their largest deviations lie between 1.01 and 3.59 µs
  at 2,000 samples each. That is a preliminary idle figure from two firmware versions, and an observed maximum is not
  a bound.
- 3 of 9 load jitter runs completed, all in one session, all invalid.
- No interrupt-latency run has ever recorded a sample.
- The stops happen in runs where Linux accesses the fabric registers or the monitor during the run, and rarely in
  idle runs. Polls go over RPMsg in every cell, so RPMsg traffic alone does not separate the cases.

## Open

Suspects, none confirmed:

1. A data race between the main loop, which reads the histogram for a result, and the interrupt handler that writes it
2. Critical sections in the main loop that keep interrupts off and delay the timer
3. A lost interrupt claim or completion, or a lost inter-core interrupt, under traffic

Not explained by any of them yet: why the interrupt handler is entered exactly once and finds nothing.

A test that would separate "RPMsg traffic" from "access to the fabric bus" is written down and has not run: load that
consists only of fast polls, against load that consists only of register reads from Linux.

Until this is closed, the project states: the agent on the fourth core stops answering under Linux load, cause open;
idle jitter is the only figure; interrupt latency is not measured; no worst-case execution time is claimed, and that
would need analysis in any case, not only measurement.
