+++
title = "A cryptography inventory with post-quantum migration planning"
description = "A platform that finds the cryptography an organisation uses, keeps one catalogue of it, checks it against policy, ranks the weak spots and plans the move to post-quantum algorithms. Attested device evidence from the Aegis project is one of its inputs."
date = '2026-11-21T09:00:00+01:00'
draft = false
weight = 30

[params]
  project = true
  platform = "Python, Go, Rego, Postgres, Docker test services, Aegis evidence packs"
  status = "Release candidate v0.1.0-rc1 pending, repository private"
  problem = "Companies use cryptography in websites, servers, certificates, keys and devices, and rarely have a list of where it is, which algorithms it uses and which are weak. Quantum computers will break much of it, and the list is needed before anything can be upgraded."
  role = "Designed and built it: the data model, the collectors, the policy checks, the risk score, the migration planner, the connector for Aegis evidence and the dashboard."
  result = "A cryptographic bill of materials (CBOM) and post-quantum readiness platform: one catalogue in the CycloneDX 1.6 format, checked against policy, ranked by risk and tracked to remediation. At closure on 6 December 2026: 2,730 tests pass, every one of 232 audit items is closed or accepted with its residual named, and the requirements matrix stands at 45 met, 3 partly met and none missing. A release candidate on one host, not proven in production."
  hardware = "A Linux PC for the platform; the Aegis bench as a read-only source of device evidence"
  tools = "Python 3.12, Go, Open Policy Agent (Rego), CycloneDX 1.6, Postgres, Docker, Next.js"
  toc = true
+++

## Status

The work was closed on 6 December 2026 as a release candidate. The repository is private, and release candidate
v0.1.0-rc1 is pending: it is prepared and not yet tagged. This page describes what was built and tested; it does not
offer a download.

## Problem

Cryptography is spread over websites, servers, applications, cloud services, certificates, keys and embedded devices. Few organisations can say where all of it is, who owns it, or which parts use algorithms that are already weak. Quantum computers add a second problem: public-key algorithms such as RSA and elliptic curves will be broken by them, and data with a long life is at risk today, because it can be recorded now and decrypted later. Nothing can be migrated until the list exists.

The project is a map and health check of all the locks in a building: which are weak, which a future tool will open, and in what order to replace them.

## My role

I designed it and built it, under a written plan and architecture decision records. Review findings went into one audit ledger, where an item is closed only when a test that runs in the suite is cited for it, or accepted with its residual named in a document.

## How it works

The platform does not replace existing security tools. It collects from them and from its own scanners, and keeps one view.

| Step | What it does |
|---|---|
| Find | Scanners for certificates and key files, TLS servers, SSH servers, software bills of materials, source code and archives; connectors for a certificate authority, a key vault, cloud key services, Kubernetes and PKCS#11; a passive network sensor, reports from other scanners, and a fleet of signed collectors with agents in Python and Go. |
| Inventory | One catalogue per tenant, modelled on the CycloneDX 1.6 cryptographic assets and exported as a CBOM, with a graph, a hash-chained history and an audit log. Each asset records how it is known: discovered, declared or attested. |
| Govern | Policy as code in Rego, such as an RSA policy of 3072 bits with a hard floor of 2048, and DES, 3DES, RC4 and ECB denied. A Python checker mirrors the rules. Findings carry exceptions and owners. |
| Prioritise | A risk score and a ranking for the post-quantum migration. |
| Act | Tickets, alerts, escalation when a deadline passes, and remediation that runs only after two people approve it: a certificate renewal or a key rotation. |

## Aegis as an input

[Aegis](/projects/fpga-soc/microchip-polarfire-soc/aegis/) is a post-quantum remote-attestation system for embedded devices. Its signed results are the strongest evidence the inventory can hold: a device proved what it runs, with keys the platform checks itself.

The connector is optional and separate. It reads evidence packs and checks them offline. On the Aegis bench, five endpoints were checked this way on 21 November 2026:

| Endpoint | Outcome in the inventory |
|---|---|
| NXP FRDM-RW612 | attested, hardware-rooted |
| Zynq UltraScale+ (OP-TEE) | attested, hardware-rooted |
| STM32H573I-DK, board 2 | attested, labelled software trust: its platform token is signed with a public development key |
| STM32H573I-DK, board 1 | quarantined, unplugged |
| Arduino Uno | unattestable, as designed |

That check was not repeated on the final images: the Aegis project is closed and its bench retired.

## Verification

State of the final tree on 6 December 2026:

| Check | Result |
|---|---|
| Test suite | 2,730 passed, 66 skipped (13 of the skips because the Docker test services were not up) |
| Test suite on Postgres | 2,764 passed, 14 skipped |
| Policy tests in Open Policy Agent | 34 of 34 |
| Dashboard tests | 122 of 122 |
| Go collector checks | pass |
| Lint, strict typing and the matrix check | clean |
| Audit ledger | 232 items: 208 closed with a test, 24 accepted with the residual named, 0 open |
| Requirements matrix | 48 rows: 45 met, 3 partly met, 0 missing |

The three rows that are only partly met: ticketing integration and the other third-party integrations, because no real account was used, and low-latency ingestion, where one tenant sustains about 84 jobs a second against a bar of 200.

## Limits, stated plainly

- The repository is private and nothing is released yet.
- It is a release candidate of the software on one host, not proven in production.
- **Hardware was not run again.** The live check of Aegis evidence dates from 21 November 2026 and was not repeated on the final images; the hardware regression planned after it was never run.
- **Cloud and ticketing integrations are synthetic only.** They were tested against local stand-ins and recorded synthetic responses; no vendor account was ever used.
- **Two gates did not run on the final tree:** the Kubernetes (k3s) gate and the SoftHSM2 gate for PKCS#11. Both passed on an earlier tree on 27 November 2026.
- The 3-hour soak and the benchmarks date from 27 and 28 November 2026 and were not repeated after the last changes.
- Never run: the application image, a load of five million assets, more than one host, failover, and an audit by a third party.
- Accepted residuals include: input that is not signed cannot be proven fresh, and job deadlines rely on synchronised clocks.
