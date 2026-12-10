+++
title = "How each number was measured"
date = '2026-12-08T00:00:00+01:00'
draft = false
description = "For every figure on the project page: where it ran, on which design version, how often it was repeated, which script produced it and which file holds it. Then what this method does not show."
weight = 10

[params]
+++

Every figure on the [project page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/) comes from
a result file in the project repository. This page names the file and the script for each one, and says how often the
measurement was repeated. The repository is private; where a file holds nothing but the result, a copy is linked.

## Board and clocks

| Item | Value | Source |
|---|---|---|
| Board | One Microchip PolarFire SoC Discovery Kit (MPFS095T), on the bench, no temperature control | |
| Fabric AXI clock (ACLK) | 125 MHz: firewall, test master, the path to memory | `results/board/fw-overhead/summary.txt` |
| Register bus clock (PCLK) | 50 MHz: mailbox, monitor, crypto block, register side of the firewall | `results/synth/hsp_fic0_with_crypto_synth_summary.txt` |
| U54 cycle counter | 600 cycles per microsecond, reported by the agent on the fourth core; one count is 1.67 ns | `results/board/hsprt/storm.json` |
| Monitor time stamp | Counts PCLK periods: 20 ns | `results/board/hsprt/irq-idle-3.json` |
| Linux clock used by the benchmarks | `CLOCK_MONOTONIC_RAW`, 1 µs resolution on this board | `results/board/crypto-mbx-dv2.json` |
| Software | Linux 6.18, OpenSSL 3.2.6 on the board; Icarus Verilog 12.0, Yosys 0.33, Z3 4.8.12, Libero SoC 2026.1 on the PC | result file headers |

## Simulation

Each block has one script that compiles its testbench with Icarus Verilog, runs it and writes the count of checks and
errors to a file. A check is one comparison of an observed value with an expected one. Simulation is deterministic, so
each script runs once per source version.

| Figure | Script | Result file |
|---|---|---|
| Firewall, 1325 checks | `scripts/sim_firewall.sh` | `results/sim/T-FW-sim.txt` |
| Mailbox, 1762 checks | `scripts/sim_mailbox.sh` | `results/sim/T-MB-sim.txt` |
| Monitor, 878 checks | `scripts/sim_monitor.sh` | `results/sim/T-MON-sim.txt` |
| System, 21, 5 and 32 checks, and 31 for the board wrapper with its interrupt outputs | `scripts/sim_system.sh` | `results/sim/T-SYS-sim.txt` |
| Crypto block: 5489 directed checks, 42 requests behind the real mailbox, 3000 published vectors per run | `scripts/sim_crypto.sh` | `results/sim/T-CR-sim.txt` |
| The same scripts on the merged version 4 sources, and 25 checks of the version 4 firewall testbench | the same, and `hardware/tb/tb_hsp_fw_dv4.v` | `results/sim-merge-dv4/` |

**Firewall latency in simulation.** `scripts/sim_system.sh` runs the test master against a modelled memory that
answers a write after 12 clock cycles and a read after 20, once with the firewall and once with the parameter
`FW_BYPASS` that removes it. 64 bursts of 16 beats per case, one run per case.
Record: [the six rows](/hsp/evidence/sim-overhead.csv) (simulation).

## Build

| Figure | How | Result file |
|---|---|---|
| Platform alone, 24,934 LUTs with the crypto block and 8,166 without | Libero synthesis of the platform as a block, `libero/synth/hsp_synth_only.tcl`. No place and route: the timing in these files is an estimate | `results/synth/hsp_fic0_with_crypto_synth_summary.txt`, `hsp_fic0_synth_summary.txt` |
| Complete fabric design, version 3: 50,788 LUTs, 29,426 flip-flops, worst setup slack 0.299 ns | `libero/build.sh 3`: synthesis, place and route, multi-corner timing, programming file | `results/synth/dv3-build-summary.txt`, `dv3-timing-summary.txt` |
| Complete fabric design, version 4: 50,799 LUTs (54.32 %), 29,506 flip-flops, worst setup slack 0.901 ns | `libero/build.sh 4` | `results/synth/dv4-build-summary.txt`, `dv4-timing-summary.txt` |

The first build of version 3 failed timing on one path and exported nothing; see
[the design versions](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/method/m02-design-versions/).

## Security tests

`security-tests/run.py` drives the design through 32-bit reads and writes of the four register pages. The simulation
backend runs the tests against the Verilog sources; the board backend sends the same accesses over one SSH session to
a small server on the board.

- **Simulation**: 26 tests, 332 checks, 38 negative controls. Each negative control is built by patching one line of
  a copy of the sources, or one expectation, and must make its named test fail.
- **Board**: one run per design version. No test starts from a reset, because the board has no software reset: the
  harness puts the blocks into a reset-like state first, counts sequence numbers and generations relative to the start
  of the test, and maps all addresses into a 1 MiB test buffer. The reversible phase is the run without the `--sticky`
  option: a test stops before the first write that only a power cycle undoes. The version 3 run made 31,979 register
  accesses in 102 s (`security-tests/results/board-dv3/board_summary.md`). The version 4 run is in
  `results/board/dv4/security/`.
- The board runs have no negative controls: a negative control needs a broken copy of the design, and only one
  design is on the board.

## Firewall overhead on the board

Design version 4, `results/board/fw-overhead/run.sh`. The script sets one allow rule over the test buffer, commits
it, and then repeats five times: firewall on, four runs; firewall off, four runs. A run is one command to the test
master (`hspctl.py tm-run`), which sends 256 bursts of 16 beats or 64 bursts of 64 beats, 4096 beats either way, as
writes or as reads, and counts the ACLK cycles for which it is busy with the run. The table on the project page
gives the smallest and largest cycle count of the five repetitions per cell.

"Off" clears the firewall's enable bit. The burst still passes through the firewall's state machine. A build without
the firewall in the path (`FW_BYPASS`) has not been on the board, so the board has no true baseline yet.

The first pass is kept as `raw-invalid-uncommitted.txt`: the allow rule had been written but not committed, so every
"on" burst was denied and the cycle counts measured error responses. It was discarded and the script repeated.

Record: [the summary](/hsp/evidence/fw-overhead-dv4-summary.txt) (board).

## Crypto through the mailbox

Design version 2, `benchmarks/crypto-mbx/crypto_mbx.py` with the C request loop `mbxio.c`, run from a temporary
directory on the board. One request is: write the frame, the fabric checks the tag, the service runs, read the
answer, acknowledge. Per cell, 128 requests in the C loop and 24 through the Python library; each request is timed
with two clock readings, and every answer is compared with a software reference (`hashlib`, `hmac`, `openssl enc`).
Throughput is the data bytes of one request divided by the mean request time.

The clock has 1 µs resolution and a request takes 5 to 25 µs, so the smallest and largest request times are quantised
and only the mean over 128 requests is used. One run, no repetition, no confidence interval. A later review of this
method lists what to change: time batches instead of single requests, at least 1000 requests per cell, three
repetitions, and a sweep over message sizes. That has not been done.

Record: [all cells](/hsp/evidence/crypto-compare-dv2.csv) (board).

## Software baseline

`benchmarks/baseline_sw.sh` runs `openssl speed` on one U54 core, single thread, two seconds per cell, with the board
otherwise idle. One run. Record: [all block sizes](/hsp/evidence/sw_u54.csv) (board).

## The chip's own protection unit

`firmware/mpu-probe/` is a bare-metal program for the fourth U54 core in machine mode. It reads the protection
registers of the three fabric interfaces and prints them on that core's serial console. It writes nothing. It ran
once; the normal image was put back afterwards and the 27 functional tests were repeated.
Record: [probe output](/hsp/evidence/mpu_probe_fic.txt) (board).

## Real-time measurements

`scripts/deploy/measure-hsprt.sh` does one session: check the SD card image, write the measurement agent
(`firmware/hsp-rt/`) to the SD card with read-back, reboot, run the cells, put the normal image back with read-back.
The Linux side is `linux/hsp/hsprt.py`.

- **Gate.** 300 requests sent back to back; the session continues only if all are answered.
- **Period jitter.** A timer on the fourth core fires every 1 ms. For each of 2,000 activations the agent records how
  far it was from its ideal time, measured with the core's cycle counter.
- **Interrupt latency.** The monitor stamps an event with its own time; the interrupt handler on the fourth core
  reads the monitor's time again and records the difference.
- **Cells.** Period jitter idle; period jitter with load from Linux, `scripts/deploy/hsprt_load.py traffic` (test
  master bursts through the firewall with repeated policy commits); interrupt latency with `hsprt_load.py events`
  (software events reported to the monitor at 100 per second), which the script runs twice per round. Three rounds,
  each run after a warm reboot.

Three sessions have run. Most cells returned nothing. The state is in
[the investigation log](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/real-time-investigation/r01-the-agent-that-stops-under-linux-load/).

## Functional tests of the board design

The 27 functional tests and 13 measurements of the
[stream acquisition project](/projects/fpga-soc/microchip-polarfire-soc/pfdaq/) are repeated after each new fabric
image, to show that the platform did not break the design it was added to. Version 4: `results/board/dv4/suite-dv4.txt`.

## Which design version each result comes from

| Result | Design version |
|---|---|
| Block and system simulations, security tests in simulation | sources of version 3, repeated on the merged sources of version 4 |
| Formal checks | per profile, see [the formal page](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/formal-verification/v01-what-is-proven-and-what-is-not/) |
| Crypto through the mailbox | 2 |
| Board security tests | 3, 4, 5 and 7, same counts |
| Adversarial pass on the board, property table | 7 |
| Firewall overhead on the board, real-time sessions, 27 functional tests | 4 |
| Software baseline, protection unit probe | no platform in the fabric; measured before version 2 |

## What this method does not show

- One board. Nothing here says how a second unit, another temperature or another supply voltage behaves.
- No statistics. The firewall overhead has five repetitions and gives a range; the crypto figures are means of one
  run; the idle jitter runs have 2,000 samples each. None has a confidence interval.
- No baseline without the firewall on the board, so the cost of the firewall in the path is known from simulation only.
- The crypto figures are from version 2 and have not been repeated on the version that is on the board.
- The simulation counts say that the checks I wrote hold. They do not measure coverage of the design.
- An observed maximum is not a bound. No worst case is derived anywhere in this project.
