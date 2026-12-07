+++
title = "Hardware security architecture and FPGA-based root of trust on PolarFire SoC"
description = "An experimental security subsystem in the FPGA fabric of a PolarFire SoC: a memory firewall on a fabric bus master, an authenticated mailbox, a security monitor and a small crypto block. Simulated, checked formally and built; not yet on the board."
date = '2026-12-07T00:00:00+01:00'
draft = false
weight = 30

[params]
  project = true
  status = "In progress"
  platform = "Microchip PolarFire SoC"
  problem = "On a chip that joins processor cores and FPGA fabric, logic in the fabric can read and write memory as a bus master. The processor's own protection does not apply to it, so something else has to decide what that master may touch, and record what it tried."
  role = "Designing and building the platform: the threat model and requirements, the firewall, mailbox and monitor, the integration and build, the Linux-side tools, and the tests. The crypto block and the register-level security tests were built in the same project by a second work stream."
  result = "So far: every block passes its simulation; the security test suite runs 26 tests with 330 checks and all 37 negative controls are detected; the complete fabric design meets timing after place and route. Two measurements were taken on the board: a software crypto baseline and a read-out of the chip's own bus protection. The platform itself has not run on the board yet."
  hardware = "Microchip PolarFire SoC Discovery Kit (MPFS095T): one E51 and four U54 RISC-V cores, FPGA fabric, 1 GB DDR4"
  tools = "Libero SoC 2026.1, Icarus Verilog, SymbiYosys, Yosys, Z3, OpenSSL 3.2.6, Python"
  toc = true
+++

## Status

In progress. This page states what exists on 7 December 2026 and marks each result by where it comes from:
**simulation**, **formal**, **build** (synthesis or place and route on the PC) or **board**. Anything not listed as
measured is pending. The repository is private and nothing is offered for download yet.

The platform has not been programmed onto the board. Every statement about its behaviour below is a simulation or
formal result, not a hardware result.

## Problem

A PolarFire SoC holds five RISC-V cores and an FPGA fabric on one chip. Logic in the fabric can be a bus master: it
reads and writes DDR memory directly, as a DMA engine does. The memory protection of the processor cores does not
apply to such a master. If that logic is wrong, or is driven by software that should not have the right, it can reach
memory that belongs to something else.

The project asks what a subsystem built in the fabric can enforce on such a path, what it costs in logic, latency and
real-time behaviour, and where its protection ends. It is a research platform. It is not a production root of trust:
keys are held in ordinary fabric registers, the board has no tamper response, and there is no side-channel protection
and no certified entropy source.

## My role

I am designing and building it: the threat model, the numbered security requirements, the firewall, the mailbox and
the monitor, the integration into the fabric design, the build and the Linux-side tools. The crypto block, its formal
checks and the register-level security test framework were built in the same project by a second work stream, against
interfaces written down first.

## Design

[![The platform in the FPGA fabric: a fabric AXI4 master goes through the memory firewall before it reaches FIC0 and DDR memory; software reaches the firewall, the monitor and the mailbox over the APB bus; the crypto block is reached only through the mailbox; firewall, mailbox and crypto block report events to the monitor, which drives one security interrupt](/hsp/diagrams/architecture.svg)](/hsp/diagrams/architecture.svg)

| Block | What it does |
|---|---|
| Memory firewall | An AXI4 filter between a fabric bus master and the path to memory. Eight address-range rules with read and write permission, default deny, and deny-all after reset in the board design. A denied burst never reaches memory; the master receives an error response and the bus does not hang. An eight-entry violation log, counters, an interrupt and a lock. |
| Secure mailbox | The only way software reaches the crypto services. Each request carries a sequence number and an HMAC tag; bad length, opcode, sequence or tag is refused without side effects, and repeated authentication failures lock the mailbox. |
| Security monitor | Counts and queues events from the other blocks (denied reads and writes, replays, authentication failures, malformed requests, policy changes) and drives one security interrupt. |
| Crypto block | AES-128 and AES-256, SHA-256, HMAC-SHA256, a small key store with typed keys, zeroize and a challenge counter. It has no bus address: software never sees a key register. The AES core is the unmodified open core by secworks (BSD 2-clause); the SHA-256 core and the control logic are this project's own. |
| Test master | A programmable AXI4 master that produces bursts and measures their latency. It stands in for a DMA engine behind the firewall. |

**Changing the policy.** The firewall holds a staged and an active rule bank. A new policy is the content of an
authenticated mailbox request that also names the firewall's current generation, and the swap is atomic, including
under traffic. A request for the wrong generation is refused.

**What it does not cover.** The firewall sees only the master placed behind it. Bus masters inside the processor
subsystem, accesses by the cores themselves and a second fabric master that is not routed through it are outside its
reach, and the page will not claim otherwise.

## Results so far

### Simulation

All testbenches run in Icarus Verilog and end with 0 errors.

| Block | Checks | Notes |
|---|---|---|
| Firewall | 1325 | allow and deny per direction, bursts across a limit, 38-bit addresses, error responses, log, counters, lock, policy swap under traffic, random transactions against a software model |
| Mailbox | 1762 | sequence, tag, length and opcode checks, lockout, malformed frames, timeouts |
| Monitor | 878 | event classes, counters, queue, interrupt masking |
| System (three configurations) | 21, 5 and 32 | test master, firewall, mailbox and monitor together; the end-to-end policy change |
| Crypto block, directed tests | 5489 | error codes, key-type separation, zeroize asserted at 330 points in each of three commands |
| Crypto block behind the real mailbox | 42 requests, 183 register checks | hash, AES, HMAC, bad tag, replay, lockout, zeroize |

The crypto block was also run against published vectors: 3000 vectors per run, with and without random stalls on the
interface. They are the NIST CAVP known-answer and multi-block files for AES-128 and AES-256 in ECB and CBC mode, the
SP 800-38A examples for CTR mode, the CAVP short and long message files and the FIPS 180-4 examples for SHA-256, and
RFC 4231 cases 1 to 4, 6 and 7 for HMAC-SHA256. All match.

**Firewall latency, simulation only.** Against a modelled memory at 125 MHz, the firewall adds 2 clock cycles to a
write burst (30 to 32) and 1 to a read burst (38 to 39). For 64 bursts of 16 beats that is 2049 to 2177 cycles for
writes (+6.2 %) and 2561 to 2625 for reads (+2.5 %). The same measurement on the board is pending.

### Formal

- **Crypto block** (SymbiYosys, Z3, Yosys): the challenge counter, zeroize, the interface protocol and the absence of
  any key read-back are proven, two cover goals are reached, and a structural check finds no path from the key
  registers to any output except the two that feed the AES and SHA cores. Each of the four deliberately planted bugs
  is found.
- **Firewall policy load**: 16 properties are proven for all reachable states and 28 cover goals are reached, on the
  firewall alone. The mutation run that confirms the properties catch injected faults was stopped before it finished,
  and the link from the mailbox to the firewall is not yet in the model. Both are pending.

### Security tests

A host-side framework attacks the simulated design through the only interface software has: 32-bit reads and writes
of the four register pages.

- 26 tests, 330 checks: 13 pass, 13 pass and document a limit, none fail.
- 37 of 37 negative controls are detected. A negative control is a deliberately broken copy of the design, or a
  deliberately wrong expectation, that must make the named test fail.
- Of the 22 numbered requirements, 7 are satisfied in simulation, 12 are partially satisfied and 3 are not tested by
  this framework. None has been tested on the board.

The limits are part of the result. Among them: the reset that removes the firewall lock is not authorised by anything
in the fabric; a request captured before a reset of both clock domains is accepted again after it; the violation log
holds eight entries, so later violations are counted but not logged until software drains it; keys are loaded in
clear text over the bus; lockout can be used by unauthenticated software to deny service; and two monitor event
classes are not driven by any block.

### Build

| Step | Result |
|---|---|
| Synthesis of the platform alone, with the crypto block | 24,934 four-input LUTs (26.8 % of the device) plus 168 for memory interfaces, 13,366 flip-flops, 14 small RAM blocks, no DSP block. Estimated timing met at 125 MHz and 50 MHz; a synthesis estimate. |
| Synthesis of the platform alone, without the crypto block | 8,166 LUTs, 4,398 flip-flops, 14 small RAM blocks |
| Place and route of the complete fabric design (the reference design, the acquisition blocks of the [stream acquisition project](/projects/fpga-soc/microchip-polarfire-soc/pfdaq/) and the platform) | Timing met in all four multi-corner checks, setup and hold. 50,568 of 93,516 four-input LUTs (54.1 %), 29,284 flip-flops (31.3 %), 64 of 64 pins placed. A programming file was exported and has not been programmed. |

### Board

Two measurements exist, and neither is of the platform.

**Software baseline.** OpenSSL 3.2.6 `speed` on one U54 core under Linux 6.18, single thread, two seconds per cell,
board otherwise idle. This is the figure the fabric crypto block will be compared with.

[![OpenSSL speed on one U54 core, software only, in megabytes per second against block size; the values are in the table below](/hsp/diagrams/sw-baseline-u54.svg)](/hsp/diagrams/sw-baseline-u54.svg)

| Algorithm | 16-byte blocks | 16,384-byte blocks |
|---|---|---|
| AES-128-CBC | 7.3 MB/s | 9.6 MB/s |
| AES-256-CBC | 5.7 MB/s | 7.0 MB/s |
| SHA-256 | 1.3 MB/s | 7.6 MB/s |
| HMAC-SHA256 | 0.7 MB/s | 7.5 MB/s |

Record: [all block sizes](/hsp/evidence/sw_u54.csv) (board).

**The chip's own bus protection.** The processor subsystem has a memory protection unit for each bus master, including
the three fabric interfaces: 16 regions each, power-of-two sizes only, and one record of the last failing access. A
read-only probe running in machine mode on the fourth U54 core read those registers on the board. For the first two
fabric interfaces all 16 regions allow read, write and execute over the whole address space with no lock bit; for the
third, 8 regions do. No failure was recorded. On this board, as the reference design configures it, the protection
unit restricts nothing for fabric masters. That is a configuration, not a defect, and the unit can be configured more
tightly. The probe wrote nothing, and the board passed its 27 functional tests afterwards with its normal image.

Record: [probe output](/hsp/evidence/mpu_probe_fic.txt) (board).

This is why the comparison in the project has three cases: no protection, the chip's own unit configured for the same
policy, and the fabric firewall. Only the first has been observed so far.

## Pending

- Programming the board with the built design, through a path with a verified rollback
- The security tests and the firewall latency on the board
- Crypto throughput and latency in the fabric against the software baseline above
- The chip's own protection unit configured and measured for the same policy
- Interrupt latency and real-time behaviour with the supervisor core handling security events
- The remaining formal work: the mutation run for the policy load and the mailbox link
- Measured boot and attestation experiments, reversible ones only

No video or board photograph exists for this project yet.

## Safety rules for the board

Every action on the board is reversible. No fuse is programmed, the debug port is not disabled, the device is not
locked, and the boot configuration is changed only with a verified way back. Only test keys are used.
