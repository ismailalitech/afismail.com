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
| Bring the hosted CI run and the local one together | Updated 29 December 2026. The workflow runs on GitHub in a private repository on every push and once a week, with actions pinned by commit hash. Its timing gate includes the STM32 option B2 result. Open: the same step in the local run and in the evidence bundle, the STM32 core-level check, and the corrected gate 1 code. The hosted leak scan uses only the generic patterns | V, open parts P |
| More on the PolarFire fabric signer | Done on one board: 10 of 10 tokens accepted and 18 of 18 attacks rejected, then again after a warm reboot (5 of 5) and from a boot image with a persistent register page (3 of 3). Open: a second board, a side-channel and timing evaluation, the BYPASS reset step, the cause of the CCACHE boot log lines (the unmodified image shows them too, note of 29 December 2026), and the full prover on the RTL in simulation | P |
| Produce COSE evidence from the RW612 and the Zynq UltraScale+ and run it through the same live check | Done for the STM32H573 and the fabric core. Open for these two, which answer the older format only | P |
| Appraise through Veraison once the ML-DSA library change merges, with a custom profile | Turns the stock signature library into stock appraisal | P |
| A real device-unique secret for the soft core | Removes the public development constant | D |
| Check how the Zynq UltraScale+ key is bound to the chip | The live run shows a stable key, not its protection | P |
| Run variant B live | Completes the variant set | P |
| Follow the go-cose pull requests | Updated 29 December 2026. The review is posted, the branch was re-tested, and the vectors and error-path tests were taken into pull request 235. The next step depends on the maintainers | V |
