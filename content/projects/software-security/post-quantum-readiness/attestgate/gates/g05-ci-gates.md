+++
title = "CI gates and the evidence bundle"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "Five gates that re-run from stored evidence on a PC with one command: integrity, acceptance, attacks, timing and leak. All five pass, 55 of 55 self tests show that each can fail, and the run is packed into an evidence bundle with a tested recipe."
weight = 40
+++

Evidence level: **V**. Host only, 21 December 2026. Nothing in this step talks to a board or to the network. The
stored tokens were produced earlier on the five boards (STM32H573, the Nexys 4 soft core, the PolarFire fabric signer, RW612 and Zynq UltraScale+) and in the synthetic vector packs.

> **Correction, 24 December 2026.** The results on this page are from 21 December 2026, with the gate 1 code of that day. A review inside this project on 24 December 2026 found that code incomplete: it accepted attacks that are not in the CI list. The figures on this page have not been replaced. See [the correction](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#correction) for the state of the bundle.

> **Update, 29 December 2026.** This page said that the workflow had not run on GitHub, that its actions were not pinned by hash and that the STM32 timing check was not in the timing gate. That is out of date. The workflow has run on GitHub since 21 December, in a private repository. The latest run looked at, on 28 December, passed 5 of 5 gates and 61 of 61 self tests, and its timing gate also recomputes the STM32 option B2 result. The figures below are those of the local run of 21 December. Both used the gate 1 code from before the correction of 24 December. See [the list of corrections](/projects/software-security/post-quantum-readiness/attestgate/reproduce-and-limits/x02-limits/#corrections-of-29-december-2026).

## What it is

One command runs five gates over the stored evidence and prints a table. The exit code is not zero if any gate
fails. The same run copies the evidence, the tools, the pre-registration and a checksum list into a dated bundle, and
the leak gate scans that bundle before it may be shared. The bundle itself is not published on this site.

What is re-run from stored evidence: the acceptance of the stored live tokens, the attack cases built from them and
from the synthetic packs, and the pre-registered timing result of the soft core. What is not re-run: the STM32 timing
checks (the hosted version does re-run option B2), the 17 RW612 and 20 Zynq UltraScale+ offline cases of the live runs (the acceptance gate uses 4 of 4 stored
quotes of each), the PolarFire simulation and build and anything live on a board.

## The five gates

| Gate | Result | What it proves | What it does not prove |
|---|---|---|---|
| integrity | PASS, 215 files | Every evidence, tool and test file has the SHA-256 in the manifest, and the manifest matches its pinned root. The bundle is internally consistent with its manifest | That the bytes came from the boards. That they are the bytes the gates looked at, unless the manifest root or the bundle checksum is compared with a copy from another channel. Neither is published yet |
| acceptance | PASS | Stock go-cose at commit b0d74ef and our claims logic accept the stored COSE tokens: STM32H573 12 of 12, soft core 10 of 10, PolarFire fabric signer 10 of 10 (one board). The older RW612 and Zynq UltraScale+ quotes, 4 of 4 each, pass the ML-DSA-65 signature check and our claims logic | That the claims logic is complete. A review inside this project on 24 December 2026 found the gate 1 logic incomplete. No outside party has reviewed it |
| attacks | PASS | 155 attack cases rejected and 16 positive controls accepted. Among them: replay 16, stale 8, forgery 8, downgrade 6, rollback 3, truncation 16, modified claims 37, flipped signature bits 18, wrong domain label 5. The other 38 (wrong key, algorithm none, trailing bytes, expiry and similar) are in no listed class | That the list of attacks is complete. The 155 are a fixed list, and the gate 1 code of this run accepted attacks outside it in the review of 24 December 2026. Attacks that need a valid signature are signed with test keys. Rollback is only meaningful on the synthetic vectors, because the live tokens carry no version floor |
| timing | PASS | The pre-registered gate 2 result is recomputed from the raw cycle counts of the soft core with the frozen thresholds. The planted leak must be flagged and the stock build must stay clean | Anything beyond one in-order core without caches. The STM32 option B2 result is in the hosted version of this gate, not in the local one. The STM32 core-level check is in neither |
| leak | PASS, 223 files, 0 hits | The bundle holds no private keys, serial numbers, network addresses, home paths or other private identifiers from a list of 19 patterns plus a local deny-list. It also scans its own two source files, except the block that defines its patterns | Anything it has no pattern for. The local deny-list is not shipped in the bundle, because it would list what it hides |

## Each gate is shown to fail

A gate that cannot fail proves nothing. The self tests delete an input or plant a bug and check that the right gate
turns red: **55 of 55 pass**. Two of them in detail:

- **Attacks.** Every rejected attack is run again against a deliberately weakened verifier, with one check switched
  off at a time. 141 of the 155 attacks are then accepted, which shows that the check that was switched off is the one
  that stopped them. The other 14 cannot be parsed at all, so no single check decides them.
- **Timing.** Leak data placed in the stock slot turns the gate to FAIL, and a missing control stops it with an error.

## The leak gate found something

The first full run had four green gates and a red leak gate. The signed tokens of the soft core carried the FPGA's
device identifier in a text claim, and because it was under the signature it could not be cut out of the stored
tokens. The firmware was changed so that it no longer reads the identifier, and the tokens were made again on the
board with the same gate: 10 of 10 accepted and 18 of 18 attacks rejected (see
[the fabric root](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/)).
After that all five gates passed, with no exception added to the leak gate. The old tokens are kept privately and are
not in the bundle.

A later audit found what the gate had missed: local folder paths written with a tilde, a temporary folder whose name
held the user name, and the gate's own two source files, which it skipped. Two patterns were added, the gate now scans
its own files except the block that defines its patterns, and the bundle copies carry `<project>` in place of the local
folder. The frozen pre-registration is among them. The bundle lists the checksum of the original and of its copy.

## Rebuilding it

The bundle carries a recipe for a clean Linux PC with no board: Python 3.12 with pinned packages, Go 1.27.4 (the stock
go-cose branch uses the Go 1.27 standard library ML-DSA), and the Go dependencies vendored inside. Check the checksum
list, create a virtual environment, install the pinned packages and run the gates. The recipe was tested in a fresh
directory and gave the same table. A container file is included but was not built.

## Honest limits

- All gates read stored evidence. They show that the evidence is consistent and that the code behaves as designed on
  it. They do not show that a board is secure today.
- The keys of the soft core derive from development constants. Freshness rests on the nonce only. The private keys of
  the synthetic vectors come from a published seed.
- The claims logic is our own code. A gate that passes on our logic is only as good as that logic, and a review inside
  this project on 24 December 2026 found gaps in the gate 1 logic. The figures on this page were produced with the logic
  from before that review.
- The local run is started by hand on one PC with one command. A GitHub Actions workflow and a Docker build now exist, and the five gates pass in a clean container with no network (self tests 55 of 55, 155 attacks rejected, 16 controls accepted, 223 files leak scanned with 0 hits). The workflow runs on GitHub in a private repository, on every push and once a week, with the actions pinned by commit hash. The hosted leak scan uses only the generic patterns, not the private deny-list.
