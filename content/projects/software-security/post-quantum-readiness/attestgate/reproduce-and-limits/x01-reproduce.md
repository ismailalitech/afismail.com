+++
title = "Reproduce"
date = '2026-12-21T00:00:00+01:00'
draft = true
description = "The commands for the host-only gate, the board timing gate, the live gate on the soft core and the figures. No keys or addresses are needed."
weight = 10
+++

Paths are relative to the project folder. The host-only parts need no board. The board parts load bitstreams into SRAM
only and never write the flash.

## Gate 1, host only

Needs Go 1.27, a checkout of the go-cose ML-DSA branch at the pinned commit, and Python with `cryptography` and `cbor2`.

    cd gates
    make gate            # builds, runs the 45 cases twice, writes gate-result.json and REPORT.md

Exit status 0 means every case was decided as expected and no attack was accepted.

## Soft core: firmware and live gate

Needs a RISC-V GCC (rv32, with the 32-bit multilib), the NEORV32 v1.13.9 tree, mldsa-native and mlkem-native v2.0.0,
and an Nexys 4 with a bitstream built in Vivado on another machine.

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
`AEGIS_EAT_COSE=1`). The script `gates/live-fabric-cose/run_board.sh` loads, uploads and runs the gate with 10 tokens
and the 18 attacks, each checked by the stock go-cose and by our claims check. `./verify_saved.sh board` re-verifies the
saved tokens offline. A host-only run with the x86 build of the prover needs no board.

## Gate 2, timing

    make -C fabricrot/firmware-timing    # stock and planted-leak images
    cd gates/timing
    make board                           # about 1.5 hours on the board, volatile only
    make                                 # checks the pre-registration, analyses; exit 0 means valid gate and stock pass

Exit status 1 means a leak was flagged in the stock build, 2 means the gate is invalid or inconclusive.

## Figures

    python3 docs/make_figures.py <output folder>

It reads the gate result files, the live COSE result and the raw timing lines and writes the four SVG figures. It uses only the Python
standard library.

## What you will not get

The RW612 live run needs the board on a network and a fixed address in the script; it is not repeatable without the
board. The key material of the vector packs is a public test seed. No real device key is part of any file here.
