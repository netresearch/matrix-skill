<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Netresearch DTT GmbH -->

# Specs

Design documents for this repository, in [OKF](https://okf.md/) form: one concept
per file, typed frontmatter, this index as the entry point.

## Design

- [ADR-001 — Keep room-read selection explicit](2026-12-02-room-read-selection.md) covers time, thread and sender restrictions.
- [ADR-002 — Retain individual bot events in room reads](2026-12-02-bot-event-grouping.md) covers reversible grouping and the cost of retrieving event IDs.

- [Live room awareness for coding agents](2026-08-13-live-room-awareness.md) — A daemon that owns the E2EE store, streams decrypted room events to a JSONL log, and accepts send/react commands over a socket, so an agent can follow a room while it works.
