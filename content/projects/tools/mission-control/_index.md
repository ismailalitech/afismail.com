+++
title = "Mission Control: a local dashboard for AI coding sessions and engineering projects"
description = "A private dashboard that runs on one PC. It shows the AI coding sessions and their sub-agents working on a project, and keeps the records of an embedded project: boards with their safety rules, releases, test runs with evidence, risks, decisions and parts."
date = '2026-12-13T09:00:00+01:00'
draft = false
weight = 10

[params]
  project = true
  platform = "Node.js, Fastify, SQLite, React, Electron"
  status = "In use on one machine, private tool"
  problem = "An engineering effort that runs in several AI coding sessions at once is hard to follow. Which session did what, what is on which board, which test proved which requirement, and what to put back if an image fails are spread over terminals and notes."
  role = "Designed and built it: the transcript reader, the database, the web interface, the project records, the command-line helper for agents and the desktop packaging."
  result = "One local page for sessions, sub-agents, token use and project records. The server listens on the loopback address only and the interface makes no outside network calls. At the last full run recorded in the project notes, 611 automated tests in 92 files."
  hardware = "A Linux PC. The desktop app was also built for Windows"
  tools = "TypeScript, Node.js, Fastify, SQLite, React, Vite, Electron, Vitest"
  toc = true
+++

## Problem

Several AI coding sessions working in parallel, each with its own sub-agents, leave transcripts. The engineering leaves facts that must not get lost: the image on a board, its checksum, the image to roll back to, and the test run that covered a requirement. Mission Control keeps both in one place. It is a tool for one person on one machine, not a product.

## What it does

**Sessions and agents**

- Reads the session transcripts from disk and shows sessions, sub-agents, tool calls, written files and token use.
- Draws the agents of a session as a graph. A sub-agent whose parent cannot be resolved is shown unattached, not guessed.
- A workspace shows up to four projects side by side.
- An agent that went silent with no evidence that it stopped is shown as unknown, never as completed.

**Project records**

- **Boards** with their safety rules, shown first on the board page.
- **Milestones** in six phases, each with a checklist.
- **Requirements**, with coverage computed from the test runs that name them.
- **Releases**: version, artifact, SHA-256, board and rollback image. The board page warns when no rollback is recorded.
- **Test runs** with result, board, release, requirement keys and evidence files.
- **Risks**, **decisions** and **parts**.

The records page runs no tool and touches no board. Agents write records through a command-line helper.

It also has tickets, notes, deadlines, a whiteboard, a file editor and a review page for git changes.

## Architecture

One process: a Fastify server, an SQLite database, a file watcher and a React page. The desktop app is an Electron window on the unchanged local server. Packages were built for Linux and Windows.

## Security

- The server binds to the loopback address, checks the Host header, and checks the Origin of every request that changes something.
- Actions that change state need a control session and are written to an audit log.
- The page makes no outside network calls.
- Removing the optional hooks takes out only the entries the tool added.

## Verification

- Automated tests run on synthetic fixtures. The last full run recorded in the project notes had 611 tests in 92 files.
- A smoke test drives a built desktop app through 32 checks against throwaway folders.
- Two written audits of security and function were done in December 2026, and the fixes were checked with the full test suite.

## Limits

- Built for one user on one machine. It was not tested with several users.
- The desktop packages are not code signed and do not update themselves.
- Token counts are exact. Costs are estimates from rates entered by hand.
- Changes made by shell commands are not attributed to an agent.
- The repository is private, so there is no download.
