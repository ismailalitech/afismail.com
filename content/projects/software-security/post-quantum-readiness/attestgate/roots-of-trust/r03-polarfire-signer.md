+++
title = "The PolarFire signer: not a root yet"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "The PolarFire SoC still signs nothing in AttestGate. The full security platform design now builds on a Linux PC with Libero SoC 2026.1 and meets timing, and a signer inside the fabric is designed. The signer is not on silicon."
weight = 30
+++

Evidence level: **D** for the signer. **V** for the toolchain step, which is a build on the host (Libero synthesis,
place and route and timing on a PC, no board). Nothing was programmed.

## Where it stands

The PolarFire SoC Discovery Kit was the gateway of the earlier
[Aegis project](/projects/fpga-soc/microchip-polarfire-soc/aegis/). It signs with a key in Linux software, so it is not
a hardware root of trust, and it signs no evidence in AttestGate. The goal is a signer inside the fabric, so that the
ML-DSA-65 key is derived and used only in the fabric and the Linux side only sees signed claims. That signer is
**not done**.

[![The top-level SmartDesign canvas of the earlier Aegis design (MPFS_DISCOVERY_KIT) in Libero SoC. Not the build described below](/aegis/libero/libero-aegis-top-canvas.png)](/aegis/libero/libero-aegis-top-canvas.png)

The picture shows the earlier Aegis design on the same kit for context: the vendor peripherals, the processor
subsystem and the small post-quantum accelerator block of that project. It is not the build on this page.

## Step 1: the full design builds on a Linux PC

The signer is meant to sit next to the
[hardware security platform](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/) (firewall,
secure mailbox, crypto block and monitor) in the fabric. Before adding anything, the whole design had to build on the
Linux PC: the Microchip reference design, the data acquisition overlay and the security platform, with Libero SoC
2026.1, synthesis, place and route and multi-corner timing. No programming file was produced.

| Item | Full design | Security platform alone |
|---|---|---|
| 4LUT | 52,345 of 93,516 (55.97 %) | 26,702 (28.55 %) |
| DFF | 30,190 (32.28 %) | 15,560 (16.64 %) |
| LSRAM | 29 of 308 | 0 |
| uSRAM | 71 of 876 | 14 |
| Math blocks | 18 of 292 | 0 |
| Worst setup slack | +0.843 ns at 125 MHz, +1.574 ns at 50 MHz | +1.763 ns at 125 MHz, +9.523 ns at 50 MHz |
| Worst hold slack | +0.003 ns at 125 MHz | +0.066 ns |
| Timing, all corners | met | met |
| Build time, peak memory | 54 min, 9.1 GiB | 12.5 min, 3.4 GiB |

Label: **V**, a build on the host. The full-design 4LUT count is after the minimum-delay repair step (50,426 before it). The
standalone run wraps the platform in a small shift-register harness so that synthesis keeps all of it. That run
treats the two bus clocks as unrelated, so it is optimistic on the one crossing between them. The full build is a flow
check: the IP cores came from the online catalogue and are newer than the ones the board's bitstream was built with,
so it is not a bit-for-bit copy of what runs on the board, and the two were not compared.

Two things stopped the first runs, both in the tools and not in the design. Libero's built-in download client looks
for the CA certificate file at the Red Hat path, so on Ubuntu it could not fetch any IP core. A link to the Ubuntu
file fixed it. Then the DMA controller's core generator turned out to be a 32-bit GTK program that needs an X display
even in batch mode. Running the build with a display set fixed that.

<!--
Libero screenshot slots for this step, to be captured from the Libero GUI into static/attestgate/libero/ and then
added here as [![caption](/attestgate/libero/NAME.png)](/attestgate/libero/NAME.png):
- libero-hsp-top-canvas.png: top-level SmartDesign canvas of the full design (MSS, FIC_0 and FIC_3 peripherals, security platform blocks)
- libero-hsp-resource-usage.png: resource usage table of the full build (4LUT 52,345 of 93,516)
- libero-hsp-timing-summary.png: multi-corner timing summary of the full build (timing met)
- libero-hsp-floorplan.png: Chip Planner view of the placed full design
- libero-hsp-design-flow.png: Design Flow panel with the completed steps
-->

## Step 2: the signer design

Label **D**. The recommended design reuses what already runs on the
[Nexys 4 soft core](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/):
the same NEORV32 core, the same measured-boot ROM and the same prover firmware, as a separate block next to the
security platform and not behind its mailbox. Linux reaches it only through a small APB byte pipe that feeds the
core's serial port inside the fabric. No bus window maps the signer's memories. Linux chooses which image is loaded,
the ROM measures it, and the key is derived from that measurement, as on the Nexys 4.

Two other options were compared and set aside: a fixed-function ML-DSA accelerator (far larger and months of work)
and the soft core plus a Keccak engine (faster, kept for later).

| Estimate for the recommended design | Value |
|---|---|
| Logic | 6,500 to 9,500 4LUT |
| Block memory | about 100 LSRAM |
| Fit next to the full design | 63 % to 66 % of the 4LUT |
| Signing at 50 MHz | about 0.7 s for one attempt, about 3 s on average |

These are **estimates**, not measurements. The cycle counts come from the Nexys 4, where the same core and firmware
ran. The logic and memory numbers are scaled from the Nexys build.

## Step 3: in progress

Porting the signer, simulating it and building it into the full design is running on the host. No result from that
step is published here yet. It will be labelled simulation or build when it is, never silicon.

## Where the trust stops

These limits apply to the design and would still apply once it is built:

- **The secret is a constant in the bitstream.** No one-time security settings are used, so anyone with the
  programming file has it.
- **JTAG and the programming file are outside the boundary.** With JTAG access the secret, the derived value and the
  key can be read from the running fabric. Anyone who can load a bitstream can clone the identity with the same
  constant.
- **Linux is outside the boundary.** It cannot read the key, but it chooses the image and can ask for any number of
  signatures.
- **No side-channel or fault protection.** A timing result covers timing only.

## Not done

- The signer on silicon, and any live token from the PolarFire SoC.
- Programming the kit with a new design. That needs a tested way back to the current bitstream first.
