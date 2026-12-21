+++
title = "CI gates and the evidence bundle"
date = '2026-12-21T00:00:00+01:00'
draft = false
description = "Five gates that re-run from stored evidence on a PC with one command: integrity, acceptance, attacks, timing and leak. All five pass, 42 of 42 self tests show that each can fail, and the run is packed into an evidence bundle with a tested recipe."
weight = 40
+++

Evidence level: **V**. Host only, 21 December 2026. Nothing in this step talks to a board or to the network. The
stored tokens were produced earlier on the four boards and in the synthetic vector packs.

## What it is

One command runs five gates over the stored evidence and prints a table. The exit code is not zero if any gate
fails. The same run copies the evidence, the tools, the pre-registration and a checksum list into a dated bundle, and
the leak gate scans that bundle before it may be shared. The bundle itself is not published on this site.

## The five gates

| Gate | Result | What it proves | What it does not prove |
|---|---|---|---|
| integrity | PASS, 192 files | Every evidence, tool and test file has the SHA-256 in the manifest, and the manifest matches its pinned root. You are looking at the same bytes the gates looked at | That the bytes came from the boards |
| acceptance | PASS | Stock go-cose at a pinned commit and our claims logic accept the stored COSE tokens: STM32H573 12 of 12, soft core 10 of 10. The older RW612 and Zynq UltraScale+ quotes, 4 of 4 each, pass the ML-DSA-65 signature check and our claims logic | That the claims logic is complete, or that anyone else has reviewed it |
| attacks | PASS | 129 attack cases rejected and 14 positive controls accepted. Classes: replay 14, stale 7, forgery 6, downgrade 5, rollback 3, truncation 14, modified claims 30, flipped signature bits 15, wrong domain label 4 | That the list of attacks is complete. Attacks that need a valid signature are signed with test keys. Rollback is only meaningful on the synthetic vectors, because the live tokens carry no version floor |
| timing | PASS | The pre-registered gate 2 result is recomputed from the raw cycle counts of the soft core with the frozen thresholds. The planted leak must be flagged and the stock build must stay clean | Anything beyond one in-order core without caches. The STM32 timing check is not in this gate yet |
| leak | PASS, 198 files, 0 hits | The bundle holds no private keys, serial numbers, network addresses, home paths or other private identifiers from a list of 17 patterns plus a deny-list | Anything it has no pattern for |

## Each gate is shown to fail

A gate that cannot fail proves nothing. The self tests delete an input or plant a bug and check that the right gate
turns red: **42 of 42 pass**. Two of them in detail:

- **Attacks.** Every rejected attack is run again against a deliberately weakened verifier, with one check switched
  off at a time. 117 of the 129 attacks are then accepted, which shows that the check that was switched off is the one
  that stopped them. The other 12 cannot be parsed at all, so no single check decides them.
- **Timing.** Leak data placed in the stock slot turns the gate to FAIL, and a missing control stops it with an error.

## The leak gate found something

The first full run had four green gates and a red leak gate. The signed tokens of the soft core carried the FPGA's
device identifier in a text claim, and because it was under the signature it could not be cut out of the stored
tokens. The firmware was changed so that it no longer reads the identifier, and the tokens were made again on the
board with the same gate: 10 of 10 accepted and 18 of 18 attacks rejected (see
[the fabric root](/projects/software-security/post-quantum-readiness/attestgate/roots-of-trust/r02-fabric-root-of-trust/)).
After that all five gates passed, with no exception added to the leak gate. The old tokens are kept privately and are
not in the bundle.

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
- The claims logic is our own code. A gate that passes on our logic is only as good as that logic.
- It runs by hand on one PC with one command. It is not wired to a hosted pipeline that runs on every change.
