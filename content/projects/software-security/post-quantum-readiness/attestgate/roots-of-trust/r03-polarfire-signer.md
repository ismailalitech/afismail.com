+++
title = "The PolarFire signer: simulated, built and run on the board"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "A signer inside the PolarFire fabric, ported from the Nexys 4 soft core: simulated on the real RTL, built with Libero SoC 2026.1, and on 21 December 2026 programmed into the fabric of the Discovery Kit, where 10 of 10 tokens passed the live gate and 18 attacks were rejected. A warm reboot and a boot image with a persistent register page gave the same measurement and key. Still one board."
weight = 30
+++

Evidence level: **L** for the run on the board (step 6). **S** for the simulation of the boot ROM in GHDL on the real RTL.
**V** for the prover under emulation and the bridge host test, which do not run the signer RTL, and for the Libero builds
of steps 1 to 5, which ran on a PC. Steps 1 to 5 describe the design as it was built, before the board run.

> **Correction, 24 December 2026.** A review inside this project on 24 December 2026 found the gate 1 claims logic of this project incomplete. The review did not look at the claims check behind the PolarFire results on this page, and the PolarFire tokens were not run through the corrected gate 1 code. The 18 attacks are a fixed list, not a measure of coverage. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).

> **Correction, 29 December 2026.** This page said that tokens travel over a pipe at 19200 baud and that signing takes seconds because of it. That was wrong. 19200 baud is only the rate at which the boot ROM takes the image. The signer then switches to 115200 baud, and most of the time per token is the signing. The notes on the boot log lines and on the Linux gateway are brought up to date too. See [the list of corrections](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#corrections-of-29-december-2026).

## Where it stands

The PolarFire SoC Discovery Kit was the gateway of the earlier
[Aegis project](/projects/fpga-soc/microchip-polarfire-soc/aegis/). Its Linux gateway signs with a key in software, so
the gateway is not a hardware root of trust. The goal of this work is a signer inside the fabric, so that the
ML-DSA-65 key is derived and used only in the fabric and the Linux side only sees signed claims. The signer exists
as RTL, passes its simulation, builds into the full design with timing met, and **now runs on the board**: on
21 December 2026 it was programmed into the fabric of the kit and passed the live gate (step 6). It is one board, with a repeat run after a warm reboot and a run from a modified boot image (see below). The gateway program of the Aegis project still signs with a software key. A separate test script has used the fabric signer for a gateway quote (see [Not done](#not-done)).

[![The top-level SmartDesign canvas in Libero SoC: CLOCKS_AND_RESETS_0, FIC_3_PERIPHERALS_0, FIC_0_PERIPHERALS_0, the large MSS_WRAPPER_0, the security platform block hsp_0 and the new signer_0 block](/attestgate/libero/libero-p2-smartdesign-top.png)](/attestgate/libero/libero-p2-smartdesign-top.png)

The top-level canvas of the integration build. `signer_0` is the small block in the middle, `hsp_0` the security
platform below it. Libero build, host only.

## Step 1: the full design builds on a Linux PC

The signer is meant to sit next to the
[hardware security platform](/projects/fpga-soc/microchip-polarfire-soc/hardware-security-platform/) (firewall,
secure mailbox, crypto block and monitor) in the fabric. Before adding anything, the whole design had to build on the
Linux PC: the Microchip reference design, the data acquisition overlay and the security platform, with Libero SoC
2026.1, synthesis, place and route and multi-corner timing. No programming file was produced in this step.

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

## Step 2: the signer design

The design reuses what already runs on the
[Nexys 4 soft core](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/):
the same NEORV32 core, the same register block for the secret and the measurement, the same measured-boot ROM image
and the same prover sources, as a separate block next to the security platform and not behind its mailbox. Linux
reaches it only through a small APB byte pipe (512-byte FIFOs each way) that drives the core's serial port inside the
fabric, with no pins. Linux chooses which image is loaded, the ROM measures it, and the key is derived from that
measurement, as on the Nexys 4. Two other options were compared and set aside: a fixed-function ML-DSA accelerator
(far larger and months of work) and the soft core plus a Keccak engine (faster, kept for later).

What changed against the Nexys 4 design:

- No random source (ring oscillators are a design-rule and timing risk here). The prover signs in the deterministic
  mode of FIPS 204 and refuses the ML-KEM commands.
- No FPGA device identifier in the derivation. A serial number passed in by Linux is not used, because Linux could lie.
- No flash. The image always comes through the pipe.
- Memories sized to 64 KB for code and 128 KB for data. The prover image is built from the same sources and differs
  from the Nexys image only in 3 bytes, the stack top.
- The boot ROM is coded as an initialised RAM whose write enable is tied low. Libero maps every ROM to logic by
  default, which cost 4,799 4LUT. In both synthesis netlists all write enables of its 4 LSRAM are tied to ground and
  its contents match the ROM image bit for bit (2,048 words of 32 bits, 0 mismatches).

## Step 3: simulation on the host

Label **S** for the GHDL run on the real RTL. Label **V** for the runs under QEMU, on x86 and over a register model:
they are host emulation and do not run the signer RTL. Nothing in this step ran on the PolarFire.

| Run | Result |
|---|---|
| GHDL 6.1.0 on the real RTL (core, register block, ROM image, pipe). The testbench acts only through the APB pipe, as Linux would | 26 of 26 checks pass: the ROM measures the uploaded image, derives the key-derivation value, locks, and the secret then reads zero. Writes to the locked registers are ignored. A start without reset is refused. A changed image gives another measurement and value. A start in bypass mode gives zero values |
| Instruction set reference (V): the prover's C code for RV32 under QEMU and for x86, fed by the ROM model | Both give the same key and the same deterministic token. The token verifies, a flipped signature bit is rejected, a one-byte image change gives another key |
| COSE gate under QEMU (V, stock go-cose plus our claims logic) | 4 of 4 tokens accepted, 18 of 18 attacks rejected |
| Linux bridge over a register model of the pipe, in front of the x86 prover (V) | 4 of 4 tokens accepted, 18 of 18 attacks rejected. This tests the bridge code, not the hardware |
| Security platform testbenches, platform RTL unchanged | mailbox, monitor, firewall and system tests pass with 0 errors. Two crypto test sets show the same few failures on the untouched copy, so they predate the signer |

The GHDL runs use a scaled clock value for the serial timing. The full prover image has not been reported running on
the RTL in simulation, only the ROM scenario.

## Step 4: the signer alone

Label **V**. Libero SoC 2026.1, MPFS095T, 50 MHz, a small pin wrapper.

| Item | Built | Estimate before |
|---|---|---|
| 4LUT | 11,108 (11.88 %): 7,076 logic plus 4,032 memory and math interface | 6,500 to 9,500 |
| DFF | 6,461 (6.91 %) | 3,000 to 3,600 |
| LSRAM | 102 (code 32, data 64, ROM 4, pipe FIFOs 2) | about 100 |
| uSRAM | 18 | 0 to 4 |
| Math blocks | 4 | 4 to 8 |
| Worst setup slack at 50 MHz | +12.020 ns | |
| Worst hold slack | +0.071 ns | |
| Timing, all corners | met | |

The estimate held for the logic itself. It missed the interface logic that the tool charges for every LSRAM block
(36 4LUT and 36 DFF each). The CPU is 5,698 4LUT of the total, the pipe 271, the register block 154.

## Step 5: the signer next to the security platform

Label **V**. The same full design as step 1 with the signer in a free APB slot, 50 MHz from the fabric clock, one
interrupt line. The security platform RTL is unchanged. No programming file was produced in this step.

| Item | With the signer | Step 1, without it |
|---|---|---|
| 4LUT | 63,590 of 93,516 (68.00 %) | 52,345 (55.97 %) |
| DFF | 36,606 (39.14 %) | 30,190 |
| LSRAM | 131 of 308 (42.5 %) | 29 |
| uSRAM | 89 of 876 | 71 |
| Math blocks | 22 of 292 | 18 |
| Worst setup slack | +0.864 ns at 125 MHz, +1.007 ns at 50 MHz | +0.843, +1.574 ns |
| Worst hold slack | +0.001 ns at 125 MHz, +0.070 ns at 50 MHz | +0.003, +0.064 ns |
| Timing, all corners | met | met |
| Build time, peak memory | 1 h 05 min, 8.76 GiB | 54 min, 9.1 GiB |

The hold margin of +0.001 ns at 125 MHz is thin. It is a clock-crossing path inside the security platform that was
already at +0.003 ns without the signer. It is met, but another change may need another placement seed. No signer
path is among the 1,000 worst setup paths. The 4LUT count is after the minimum-delay repair (61,571 before it), and
the total stays under the 70 % limit set for this step.

**Boundary check on the netlist.** The 44 nets that cross the `signer_0` boundary are the clock, the reset, the APB
signals of its slot, the interrupt and pipe register nets that synthesis moved across. No net of the CPU, its code
and data memories, the boot ROM or the register block leaves the block, so no bus window of the processor subsystem
reaches the signer's memories.

[![Zoom on the SmartDesign canvas: signer_0 with PCLK, PRESETN, an APB_TARGET port and an IRQ output, hsp_0 with four APB targets, an AXI4 initiator and three interrupt outputs, and FIC_0_PERIPHERALS_0](/attestgate/libero/libero-p2-smartdesign-zoom.png)](/attestgate/libero/libero-p2-smartdesign-zoom.png)

The signer has one APB target port on the FIC_3 APB fabric, a clock, a reset and one interrupt. Nothing else
connects to it. Host build.

[![The Libero Design Hierarchy: hsp_fic0 expanded to the firewall, APB clock crossing, crypto, mailbox, monitor, pulse sync and test master, and signer_top expanded to the NEORV32 core complex, bus gateway, code and data memories, UART and boot ROM](/attestgate/libero/libero-p2-hierarchy.png)](/attestgate/libero/libero-p2-hierarchy.png)

The design hierarchy with both blocks expanded. Host build.

[![The Libero compile report Resource Usage table after synthesis: 4LUT 61571 of 93516 (65.84 %), DFF 36605, uSRAM 89 of 876, LSRAM 131 of 308 (42.53 %), Math 22 of 292](/attestgate/libero/libero-p2-resource-usage.png)](/attestgate/libero/libero-p2-resource-usage.png)

[![The place and route log: four minimum-delay repair iterations (487, 398, 20 and 0 violating paths) and the final Resource Usage table: 4LUT 63590 of 93516 (68.00 %), DFF 36606, Logic Element 66805 (71.44 %), 58 locked I/O](/attestgate/libero/libero-p2-pnr-log-resources.png)](/attestgate/libero/libero-p2-pnr-log-resources.png)

Two different shots on purpose. The first table is the compile report after synthesis, before the minimum-delay
repair. The second is the place and route log, where the repair adds about 2,000 4LUT, and gives the final 63,590. Host build.

[![The SmartTime multi-corner maximum-delay summary, post-layout: worst slack 0.864 ns on the 125 MHz clock and 1.007 ns on the 50 MHz clock, both in slow_lv_ht](/attestgate/libero/libero-p2-timing-summary.png)](/attestgate/libero/libero-p2-timing-summary.png)

[![The SmartTime multi-corner minimum-delay summary, post-layout: worst slack 0.001 ns on the 125 MHz clock in fast_hv_lt and 0.070 ns on the 50 MHz clock in slow_lv_lt](/attestgate/libero/libero-p2-timing-hold.png)](/attestgate/libero/libero-p2-timing-hold.png)

Setup and hold summaries over three corners. Both met. Host build.

[![The Libero Design Flow panel with green check marks on Implement Design, Synthesize, Place and Route and Verify Timing, and no mark on the programming steps](/attestgate/libero/libero-p2-design-flow.png)](/attestgate/libero/libero-p2-design-flow.png)

In this build the flow stops after timing. The programming steps were not run here. Host build.

## Step 6: on the board

Label **L**, 21 December 2026. One board, three runs.

**Programming.** The board is the Microchip PolarFire SoC Discovery Kit (MPFS095T). Only the fabric was programmed,
with Libero SoC 2026.1 and a FlashPro5. The signer job holds the fabric and sNVM init clients only: no eNVM, no
security data, no fuses and no lock bits. The eNVM digest is unchanged (55b85278...). Verify passed. Design version 88,
checksum ADEB, fabric digest 55fdc386...

**Boot.** The boot ROM measured the 63,828 byte signer image. The measurement (edf44e88...) equals the SHA-256 of the
63,812 byte prover image. The key was derived from that measurement (the CDI) and locked, and the signer printed
`# ready`. The ML-DSA-65 key fingerprint starts with 234e5bb1... The init (key generation) took 24.5 million cycles at the
50 MHz clock.

**Gate.** The same live gate as for the other roots, 13 requests. 10 of 10 genuine tokens, 3,612 bytes each, were
accepted by the stock go-cose verifier (pinned commit b0d74ef) and by our claims logic. 18 attack cases were
rejected. Signing took about 1 to 8 s per token (1.3 to 7.9 s observed), over an APB pipe at 115200 baud.
The boot ROM took the image at 19200 baud before that.

**Tamper case.** A signer image with one byte changed gave a different measurement (89e3960a...) and a different key
(331cbd4f...). Genuine tokens checked against the original reference were rejected.

**Repeat after a warm reboot.** After a warm Linux reboot the signer booted again with the same measurement (edf44e88...)
and the same key (234e5bb1...). 5 of 5 tokens were accepted and 18 attacks were rejected, in 8 requests. The notes of this rerun are not published, and the evidence bundle does not hold its tokens.

**Persistent register page.** The device tree of the vendor SD boot image was modified. A UIO node was added for the
signer's 4 KB register page at 0x4000_0000, and three vendor reference-design nodes (PWM, I2C and serial) that overlap
the same page were disabled. The boot image is not signed (hash nodes only) and the original file is kept for rollback.
After that the board boots with the register page visible and no runtime overlay. The firewall is enforcing and the counters are 0.
The signer booted with the same measurement and key, 3 of 3 tokens were accepted and 18 attacks were rejected.
The boot log shows one CCACHE DataError and one DataFail line. The unmodified image had already shown the same two kinds of line in a
boot earlier that day, so the edited device tree is not what introduced them. The DataFail address was the same and the DataError address
was 16 bytes lower. The fabric held an earlier design in that boot, so this is not a controlled comparison. The cause is
not known and stays an open point.

**Limits of these runs.**

- One board. Two runs on the original image path and one from the modified boot image.
- The cause of the CCACHE DataError and DataFail lines in the boot log is not known. The unmodified image shows such lines too.
- The key is derived from the image measurement, so a changed image is a different identity by design.
- It is not a side-channel or timing evaluation of the fabric signer.
- The register page is now persistent only through an edited, unsigned boot image. The three vendor nodes it overlaps are disabled.
- The BYPASS reset step was not run. The pipe script has no supported command for it.
- A token takes seconds, mostly because of the signing itself. No performance claim is made.

## Signing time

On the board the signer took about 1 to 8 s per token, seen through a 115200 baud pipe (1.3 to 7.9 s observed). By
calculation about 0.6 s of that is the transfer of the token, which is sent as hexadecimal text. That is
not a performance figure. The earlier estimate of about 0.7 s for a one-attempt signature and about 3 s on average at
50 MHz came from the cycle counts of the same core and firmware on the Nexys 4. It was not checked at the signer
itself.

## Where the trust stops

These limits hold for the design, including on the board:

- **The secret is a constant in the bitstream.** No permanent security settings are used, by rule, so anyone with
  the programming file or a bitstream readback has it.
- **JTAG and the programming file are outside the boundary.** With JTAG and SmartDebug the secret, the derived value
  and the key can be read from the running fabric. Synthesis put the measurement and derived-value registers in small RAM blocks that
  read as zero after a reset but keep the old values physically until the ROM writes them, which only such a reader
  could see. Anyone who can load a bitstream can clone the identity with the same
  constant.
- **Linux is outside the boundary.** It cannot read the key, but it chooses the image and can ask for any number of
  signatures.
- **No side-channel or fault protection.** A timing result covers timing only.
- **Deterministic signing.** There is no random source in the fabric signer.

## Not done

- More than one board, and a side-channel or timing evaluation of the fabric signer.
- The BYPASS reset step on the board.
- Running the full prover on the RTL in simulation.
- The gateway program of the earlier project using this signer. The program is unchanged, signs with a software key and is
  not installed on the current boot image. Added on 29 December 2026: late on 21 December a separate test script on the board
  built the gateway's quote and let the fabric signer sign it. 5 of 5 quotes were accepted by our own check on the PC. The
  files of that test are not published.
