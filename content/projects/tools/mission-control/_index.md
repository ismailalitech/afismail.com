+++
title = "Mission Control: a local dashboard for AI coding sessions and engineering projects"
description = "A private, local-first dashboard that runs on one PC. It shows the AI coding sessions and their sub-agents working on a project, and keeps the records of an embedded project: boards with their safety rules, releases, test runs with evidence, risks, decisions and parts."
date = '2026-12-13T09:00:00+01:00'
draft = true
weight = 10

[params]
  project = true
  platform = "Node.js, Fastify, SQLite, React, Electron"
  status = "In use on one machine, private tool"
  problem = "An engineering effort that runs in several AI coding sessions at once is hard to follow. Which session did what, what is on which board, which test proved which requirement, and what to put back if an image fails are spread over terminals and notes."
  role = "Designed and built it: the transcript reader, the database, the web interface, the project records, the command-line helper for agents and the desktop packaging."
  result = "One local page for sessions, sub-agents, messages, notices and project records. The server listens on the loopback address only and the interface makes no outside network calls. Three written security reviews were done in December 2026. Most findings were fixed; what stays open is under Limits."
  hardware = "A Linux PC. The desktop app was also built for Windows"
  tools = "TypeScript, Node.js, Fastify, SQLite, React, Vite, Electron, Vitest"
  toc = true
+++

## Problem

Several AI coding sessions working in parallel, each with its own sub-agents, leave transcripts. The engineering leaves facts that must not get lost: the image on a board, its checksum, the image to roll back to, and the test run that covered a requirement. Mission Control keeps both in one place. It is a tool for one person on one machine, not a product. The data is on disk, the server listens on the loopback address and the page makes no outside network calls. Optional GitHub and Google Calendar features contact those services from the server when they are used.

## What it does

**Fleet board**

- Reads the session transcripts from disk and shows sessions, sub-agents, tool calls, written files and token use.
- Draws the agents of a session as a graph. A sub-agent whose parent cannot be resolved is shown unattached, not guessed.
- An agent that went silent with no evidence that it stopped is shown as unknown, never as completed.
- A workspace shows up to four projects side by side.

**Message inbox per session**

- The owner can leave a short text message for a session. The agent reads it only when it asks, at a task boundary, and can reply.
- A message is stored text and nothing else. Nothing runs it, types it into a terminal or passes it to a shell. Both sides treat it as data, and the page shows it as plain text.
- Text is redacted for secret shapes before it is stored. Notices and audit rows never carry the message text.
- Each session has its own conversation and its own unread counter.

**Unread counter and notification centre**

- The number of unread notices plus open permission requests shows in the browser tab title, for example "(3) Mission Control", and in a drawn icon. The count is capped at 99+.
- A bell keeps the notice history with an unread count. Toasts appear at the top right and stay longer for warnings and errors.
- Sources are agents, Claude Code's own notices, permission requests, deadlines, plan-limit and context-size warnings, failed test runs and high risks.

**Record keeping for an embedded project**

- **Boards** with their safety rules, shown first on the board page.
- **Milestones** in six phases, each with a checklist.
- **Requirements**, with coverage computed from the test runs that name them.
- **Releases**: version, artifact, SHA-256, board and rollback image. The board page warns when no rollback is recorded.
- **Test runs** with result, board, release, requirement keys and evidence files.
- **Risks**, **decisions** and **parts**.

Agents write these records through a command-line helper. An agent can add and change records. It cannot delete or restore them, create a board, or change a board's name, state or safety rules. The records page runs no tool and touches no board.

It also has tickets, notes, deadlines, a whiteboard, a file editor and a review page for git changes.

## Architecture

One process: a Fastify server, an SQLite database, a file watcher and a React page. The desktop app is an Electron window on the unchanged local server. Packages were built for Linux and Windows.

## Security hardening

Written security reviews were done on 7, 8 and 24 December 2026, inside the project, not by an outside party. Each finding was fixed in code, accepted with a written reason, or left open. In general terms, the classes of finding handled on 24 December were:

| Class | What was wrong | Change |
|---|---|---|
| Credentials on private reads | Many read routes answered without a credential. | Reads are refused by default. A route is public only if it is on a short list, and a test walks every read route in the source. |
| Path-encoding bypass | An encoded spelling of a path stepped around an exemption in the auth check. | Every rule now uses the route the router matched, not the raw URL. |
| Redaction | Many secret shapes were not masked, and agent-written text was stored unmasked. | More shapes are masked, and agent text, notices and permission requests are masked before storage. It knows shapes, not every secret. |
| Credential handling | A helper command exposed a local credential more widely than needed. | The credential no longer appears on the command line. |
| Cross-session access | One agent could reach the inbox of another session. | Access is now limited to the agent's own session. |
| Stream and lock behaviour | The live stream stayed open after its session ended, and failed unlock attempts were shared between accounts. | The stream ends with the session, and attempts are counted per peer. |

source: the project's security review notes of 7, 8 and 24 December 2026.

The server also checks the Host header and the Origin of every request that changes something. Actions that change state need a control session and are written to an audit log. Removing the optional hooks takes out only the entries the tool added.

## Verification

- Automated tests run on synthetic fixtures. The security fixes of 24 December came with tests, including one that checks other spellings of every exempt route.
- The full suite passed after the fixes of the 8 December audit: 601 of 601 tests in 91 files. source: the security and function audit of 8 December 2026.

## Limits

- The trust model is one operating-system account. It is not a boundary between programs that run as the same user. This was accepted by design: it cannot be closed inside one account. A stricter mode exists (a secret prompt), and each grant is audited.
- It is not a hardened multi-user system. It was not tested with several users.
- Redaction knows secret shapes, not every secret. It also masks some harmless text.
- Some dependency advisories remain open after the framework upgrade.
- The desktop packages are not code signed and do not update themselves.
- Token counts are exact. Costs are estimates from rates entered by hand.
- Changes made by shell commands are not attributed to an agent.
- The repository is private, so there is no download.
