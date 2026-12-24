+++
title = "How each result was produced"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "The commands that produced each result: the host-only gate, the two timing gates, the live gates on the boards, the PolarFire simulation and build, the CI gates and the figures, with the tool versions. No secret keys are needed."
weight = 10
+++

Paths are relative to the project folder. The folder and the evidence bundle are not published yet, so this page
records how each result was produced. It is not yet something a reader can run.
The host-only parts need no board. The soft-core parts load bitstreams into SRAM only and never write the flash.

## Gate 1, host only

Needs Go 1.27, a checkout of the go-cose ML-DSA branch at commit b0d74ef (the branch
has moved since, the results are tied to b0d74ef, which is vendored in the bundle), and Python with `cryptography` and `cbor2`.

    cd gates
    make gate            # builds, runs the 45 cases twice, writes gate-result.json and REPORT.md

Exit status 0 means every case was decided as expected and none of the 39 attacks in the matrix was accepted.

The published numbers come from the run of 20 December 2026. The gate code was corrected on 24 December 2026 after a
review inside this project, see [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction).
The corrected code still decides the 45 cases as expected, but `make gate` now runs other code than the published run did.

## Soft core: firmware and live gate

Needs a RISC-V GCC (rv32, with the 32-bit multilib), the NEORV32 v1.13.9 tree, mldsa-native and mlkem-native v2.0.0,
and a Nexys 4 with a bitstream built in Vivado on another machine.

    cd fabricrot/firmware
    make fw                              # image and its SHA-256 (the reference value for variants B and C)
    host/run_native_test.sh              # PC tests: x86 and RV32 under emulation, variants, loader
    # load the bitstream into SRAM with openFPGALoader, then:
    python3 upload.py --port <serial port> build/neorv32/neorv32_exe.bin
    host/fabric_bridge.py --tty <serial port> --port 7444
    host/live_fabric.py --link tcp:127.0.0.1:7444 --image build/neorv32/fabric_prover.bin --out evidence/live.json

For variant A pass `--ref-app <measurement printed by the boot ROM>` instead of `--image`, and press the CPU reset
before every upload.

## Live COSE evidence from the fabric core

Variant A bitstream loaded into SRAM, then the COSE build of the prover (the SDK's own encoder, switched on with
`AEGIS_EAT_COSE=1`, built without the device identifier). The script `gates/live-fabric-cose-nodna/run_board.sh` loads, uploads and runs the gate with 10 tokens
and the 18 attacks, each checked by the stock go-cose and by our claims check. `./verify_saved.sh board` re-verifies the
saved tokens offline. A host-only run with the x86 build of the prover needs no board.

## STM32H573, RW612 and Zynq UltraScale+ live gates

    gates/live-stm32/run_board.sh        # STM32H573I-DK over the debug probe's serial port: 20 requests, then the 18 attacks
    python3 gates/live-rw612/live_rw612.py     # FRDM-RW612 over the bench network: PQKEY and PQCHAL, then 17 cases
    python3 gates/live-zynqmp/live_zynqmp.py   # Zynq UltraScale+ over the bench network: PQKEY and PQCHAL, then 20 cases

Each needs the board with the Aegis images of the earlier project. Each script sends only valid requests and runs every
attack on the PC against the saved tokens. The STM32 script also needs the image files to compute the reference
measurements, and the Zynq script the boot image of the card.

## Gate 2, timing

    make -C fabricrot/firmware-timing    # stock and planted-leak images
    cd gates/timing
    make board                           # about 1.5 hours on the board, volatile only
    make                                 # checks the pre-registration, analyses. Exit 0 means valid gate and stock pass

Exit status 1 means a leak was flagged in the stock build, 2 means the gate is invalid or inconclusive.

## Timing check on the STM32H573 core

Needs an Arm GCC, pyOCD and the STM32H573I-DK with the debug probe. The harness runs from secure SRAM only and the
board is reset at the end. Take a read-only flash backup first.

    make -C gates/tvla-stm32/fw          # stock, branch, leak and table harness images
    gates/tvla-stm32/host/run_s2.sh      # the 13 pre-registered runs, about 30 minutes, refuses if the plan changed
    gates/tvla-stm32/host/run_s3.sh      # analysis, REPORT.md and gate-result.json

`run_s2.sh --dry` runs the same pipeline on synthetic data without a board.

## PolarFire signer, host side

    hsp-work/signer/sim/run_sim.sh rom   # boot ROM scenario in GHDL on the real RTL, through the APB pipe: 26 checks
    hsp-work/run/p2-build.sh             # full design with the signer in Libero SoC, about 54 minutes, no programming

The runs of the prover under QEMU and on x86, and of the Linux bridge over a register model, are in
`hsp-work/signer/fw` and `hsp-work/signer/linux`. Nothing here programs the board. The board run of 21 December 2026 used Libero SoC 2026.1 and a FlashPro5 for the fabric and the live gate of the other roots. Its steps are not scripted here.

## CI gates, host only

    make -C ci all                       # the five gates and the evidence bundle. Exit 0 means all passed
    make -C ci selftest                  # 55 tests: deleted inputs and planted bugs must turn gates red

The published CI figures come from the run of 21 December 2026, with the gate 1 code of that day. See
[the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction) for the state of the bundle.

## Figures

    python3 docs/make_figures.py <output folder>

It reads the gate result files, the live COSE result and the raw timing lines and writes the four SVG figures. It uses only the Python
standard library.

## Versions

| Tool | Version |
|---|---|
| Python, with cryptography, cbor2, numpy, scipy | 3.12, with 51.0.1, 6.3.0, 1.26.4, 1.11.4 (the CI gates) |
| Go | 1.27.4 |
| go-cose | ML-DSA branch of pull request 235 at commit b0d74ef |
| RISC-V GCC (riscv64-unknown-elf, rv32 multilib) | 13.2.0 |
| Arm GCC (arm-none-eabi) | 13.2.1 (13.2.rel1) |
| QEMU user mode (qemu-riscv32) | 8.2.2 |
| pyOCD | 0.47.0 |
| openFPGALoader | 0.12.0 |
| GHDL | 6.1.0 |
| NEORV32, mldsa-native, mlkem-native | v1.13.9, v2.0.0, v2.0.0 |
| Libero SoC | 2026.1 |
| Vivado | built on another machine, version not recorded in the project folder |

## What you will not get

The live runs of the RW612, the STM32H573 and the Zynq UltraScale+ need those boards with the Aegis images and are not
repeatable without them. The RW612 and Zynq scripts need the board's address on the bench network. The key material of the vector packs is a public test seed. No private key of a real device is part of any file here.
