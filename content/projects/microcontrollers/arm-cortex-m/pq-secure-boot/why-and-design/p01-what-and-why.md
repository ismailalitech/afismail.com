+++
title = "What and why"
date = '2026-12-23T08:00:00+01:00'
draft = true
description = "What a post-quantum signature check in the bootloader means, why this board, and what the question of the project is."
weight = 10

[params]
  board = "STM32H573I-DK"
  core = "Cortex-M33"
  level = "Intermediate"
+++

## The question

How much does it cost, in flash, RAM and boot time, to make the second-stage bootloader of a TF-M system check an ML-DSA-65 signature, and does the board still boot and still reject bad images? The headline of the project is the measured cost, not a claim of a new kind of device.

## Why firmware signatures

A signature check on firmware is verify-only code. The device never signs, so the code that must fit into the bootloader is small: no key generation, no signing, no randomised API. Verification is also the part that has to be right every boot. That makes it a good first target for a post-quantum scheme.

## The board and its starting point

The board is an STM32H573I-DK with TrustZone enabled, an OEM-iRoT boot configuration, a BL2 and two images (secure and non-secure), and the product state Open. BL2 is the stage that was changed. The vendor boot ROM and the first-stage path were left untouched.

## What was already known

| Fact | Origin |
|---|---|
| MCUboot pull request for LMS still open on 23 Dec 2026; issue for an ML-DSA key type open with no pull request | upstream check, read on GitHub |
| TF-M has no ML-DSA in its boot code; TF-M v2.3.1 was the latest release on 23 Dec 2026 | upstream check, read on 23 Dec 2026 |
| Stock BL2 here uses ECDSA P-256 (`MCUBOOT_SIGN_EC256`), image number 2 | build inspection |
| Stock BL2 swap mode is swap using scratch with revert | build inspection |
| The "OTP" of this build is emulated in ordinary flash, so key hash and counters are rewritable | build inspection |

The last row matters for the safety rules of the bench: nothing in this project writes a one-time bit.

## Scope

In: ML-DSA-65 verify in BL2, a hybrid mode, a signing tool, host tests, on-target negatives, boot-time measurements. Out of scope: LMS, SUIT and COSE manifests, key rotation, fault injection and side-channels, a post-quantum-signed BL2, encrypted images, hardware security modules and locked product states.
