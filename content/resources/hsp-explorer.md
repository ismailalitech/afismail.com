+++
title = "Hardware Security Platform architecture explorer"
description = "Every component and connection of the experimental security subsystem in the fabric of a PolarFire SoC: select a block or a line, or play four walks step by step, each step labelled with where its claim comes from."
weight = 75

[params]
  topics = ["Tool"]
  toc = true
+++

An interactive map of the [Hardware Security Platform](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/),
the experimental security subsystem in the fabric of a PolarFire SoC, at design version 8 (the production profile,
on the board) as documented on 10 December 2026. Select a box to see what it does, what it connects to, how far it
has been checked and which page explains it.
Select a line to see what it carries. Four walks play one case at a time. It runs in the browser and sends nothing.

**[Open the explorer](/hsp/explorer/)**

## What it shows

- **Components.** The Linux cores, the fourth core with its measurement agent, the memory firewall, the secure mailbox,
  the security monitor, the crypto engine (AES, SHA-256, HMAC), the policy commit path, the processor subsystem's own
  DMA, DDR and shared memory, and the test master.
- **Connections.** Register access over APB, the AXI4 memory path, the internal interfaces between the blocks, events
  and interrupts, the messages to the fourth core, and the one path that does not pass the firewall, drawn in red.
- **Walks.** An authenticated policy commit; a transaction denied by the firewall; the mailbox lockout after bad tags,
  with its documented limits; and the DMA path that bypasses the firewall, which is a documented bypass.

## What the labels mean

Every component, connection and step carries one or more labels, shown as a letter and in words.

| Label | Meaning |
|---|---|
| B, measured on the board | A test or measurement on the Discovery Kit with the platform programmed. |
| F, formal proof | A proof in the formal model of the source, not of the placed design. |
| S, simulation only | Checked in simulation of the real RTL; not shown on the board. |
| U, undecided | The formal run did not finish: the one-byte-too-wide limit mutation M16 on every version, and the write channel of the firewall decision check on the 32-bit generation (version 5, merged into version 8). Covered by simulation only. |
| N, not satisfied | The property is not met, or the test shows the limit. The step says which. |

The project is experimental and is not a production root of trust. A label says what was shown, not that the block
is secure. The [decisions and limits](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/decisions-and-limits/d01-decisions-and-limits/)
page lists what the platform does not protect.

## Where the data comes from

Everything on the map comes from one file, [`architecture.yaml`](/hsp/architecture.yaml), written from the project's
own documents. The build stops if a step has no label or a link points at a page that does not exist.

## Related

- [Board validation of version 7](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/board-validation-dv7/)
- [What is proven, and what is not](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/formal-verification/v01-what-is-proven-and-what-is-not/)
