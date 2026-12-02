---
# SPDX-License-Identifier: CC-BY-SA-4.0
# SPDX-FileCopyrightText: Netresearch DTT GmbH
type: design
title: ADR-002 — Retain individual bot events in room reads
description: Measured cost of reversible grouping of repeated bot events.
resource: https://github.com/netresearch/matrix-skill/tree/main/docs/specs/2026-12-02-bot-event-grouping.md
tags: [matrix, e2ee, design, decision]
timestamp: 2026-12-02T00:00:00+01:00
---

# ADR-002 — Retain individual bot events in room reads

**Status:** Proposed

**Date:** 2026-12-02

## Context

The candidate compacted repeated messages from one verified bot sender. All
fields except event ID and time had to match, including formatted content
and encryption metadata. References retained position, ID and time.
Unreadable encrypted placeholders and all other senders stayed intact.

## Decision

Keep individual events in the reader output. Defer reversible bot groups.

## Evidence

The candidate reproduced every original event after decoding in 17
snapshots. Of 965 events inside the study period, 38 repeats all came from a
single 120-event sample. That sample fell from 50,043 to 41,130 stdout tokens.
Across all windows the reduction was 282,487 to 273,574 (3.16%,
`o200k_base`). The historical read in that room asked for one event.
Replaying 32 observed room/limit combinations against later snapshots found
zero groups. Twenty-two calls had requested JSON. The remaining ten verified
event selection only. This replay cannot recover the exact earlier responses.

On fictional fixtures with predetermined answers, Claude Haiku 5.5 extracted
counts, IDs and human decisions from each representation. In the clarified
single-step task, both arms were correct 8/8. Grouping raised total model
tokens from 37,484 to 42,988 (+14.7%).

A separate native-reader comparison used a frozen test transport, a main
and a held-out case, both orders and a disabled prompt cache. The model
filtered by message text for event IDs and content. Group counts could signal
that more IDs were needed, prompting an original-view lookup. Provider
totals include fresh input, output, shell attempts and every follow-up.

| Reader output | Content exact | Followed specified commands | Tool calls / original-view reloads | Tool output tokens | Total model tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Individual events | 4/4 | 2/4 | 7 / 1 | 687 | 45,173 |
| Bot groups | 4/4 | 0/4 | 12 / 4 | 1,070 | 67,296 |

The bot-group arm used 49.0% more model tokens per content-correct answer.
That difference covers all model and shell activity, including attempts to
format the output. The arms also differed in tool calls, original-view
reloads and adherence to the specified commands. This comparison cannot
isolate the cost of a reload.

## Consequences and reconsideration

A text filter can return the IDs of all matching messages directly.
Revisit when real requested read limits regularly contain exact repeats and a
candidate lets the filter recover every required event ID in order. Compare
against individual events on held-out searches, including human decisions,
unreadable events and similar messages with different metadata. Include all
reloads and require lower model tokens per correct answer.
