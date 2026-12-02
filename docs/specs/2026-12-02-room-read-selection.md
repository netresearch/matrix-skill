---
# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: Netresearch DTT GmbH
type: design
title: ADR-001 — Keep room-read selection explicit
description: Evidence and reconsideration criteria for time, thread and sender selection.
resource: https://github.com/netresearch/matrix-skill/tree/main/docs/specs/2026-12-02-room-read-selection.md
tags: [matrix, e2ee, design, decision]
timestamp: 2026-12-02T00:00:00+01:00
---

# ADR-001 — Keep room-read selection explicit

**Status:** Proposed

**Date:** 2026-12-02

## Context

An automatic time window, thread restriction or sender restriction could
reduce what the model sees during a room search. The existing reader accepts
a room and limit. A caller can select the evidence required by the question
before returning results to the model.

## Decision

Keep selection tied to the requested search. Defer automatic restrictions
by time, thread or sender.

## Evidence

Across 17 event-ID-deduplicated snapshots, restricting 1,284 events to the
study period left 965. Equally formatted JSON fell from 351,688 to 282,487
tokens (`o200k_base`). These are reader-output sizes. A historical message
search had already filtered locally and returned only 235 tokens in the
entire tool response.

To test recall, repeat the historical search predicate at its original
limit of 400, then compare matching event IDs against the two known hits.
The later snapshot returned 365 events, of which 312 already existed at
the original search time. Both known IDs matched. A 24-hour window and a
seven-day window each missed one. A 30-day window preserved both on this
case. The original task specified no time boundary.

The retrieved data contained no thread relationship fields to validate a
thread restriction. The study did not establish recall or token savings for
a sender restriction. The one identified bot sender used in the
[grouping experiment](2026-12-02-bot-event-grouping.md) defined which events
could be represented as duplicates. It did not define the scope of a search.

## Consequences and reconsideration

A caller can still narrow a query when its scope is known. Reopen the time
or sender comparison when recorded tasks routinely specify a time range or
set of authors. Reopen the thread comparison when the reader exposes thread
relations on replies and their roots. Use held-out searches with independently
known target IDs, including older hits and cross-sender replies.
Compare recall and all model input, output and
follow-up reads against the existing locally filtered search. A candidate
should retain every required event and reduce tokens per correct answer.
