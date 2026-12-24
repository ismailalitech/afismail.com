+++
title = "Roadmap"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "What would raise the evidence level, in the order that matters, with the label each item has today."
weight = 30
+++

| Next step | Why | Label today |
|---|---|---|
| A review of the claims logic by an outside party | The only reviews so far were done inside this project. The one of 24 December 2026 found the gate 1 logic incomplete | P |
| Put the claims checks of the live scripts through the attack sets of that review, or move the live scripts to the corrected gate 1 code | They are separate code and were not part of the review | P |
| Run the CI gates in a hosted pipeline on every change, and add the STM32 timing check to the timing gate | Workflow written and tested locally in a container, not yet run on a hosted service. Actions are not pinned by hash and the hosted leak scan uses only the generic patterns. The STM32 timing checks, including the in-partition option B2 result, are still not part of the timing gate | P |
| More on the PolarFire fabric signer | Done on one board: 10 of 10 tokens accepted and 18 of 18 attacks rejected, then again after a warm reboot (5 of 5) and from a boot image with a persistent register page (3 of 3). Open: a second board, a side-channel and timing evaluation, the BYPASS reset step, the CCACHE boot log lines of the modified image, and the full prover on the RTL in simulation | P |
| Produce COSE evidence from the RW612 and the Zynq UltraScale+ and run it through the same live check | Done for the STM32H573 and the fabric core. Open for these two, which answer the older format only | P |
| Appraise through Veraison once the ML-DSA library change merges, with a custom profile | Turns the stock signature library into stock appraisal | P |
| A real device-unique secret for the soft core | Removes the public development constant | D |
| Check how the Zynq UltraScale+ key is bound to the chip | The live run shows a stable key, not its protection | P |
| Run variant B live | Completes the variant set | P |
| Follow the go-cose pull requests | The review is posted, the branch was re-tested, and the conformance vectors are open as pull request 238. The next step depends on the maintainers | V |
