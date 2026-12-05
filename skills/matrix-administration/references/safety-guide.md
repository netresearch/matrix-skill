<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Lufox Digital GmbH -->

# Safety guide

These scripts hold a **Synapse server-admin token**. A bad command is visible homeserver-wide and a few are not reversible. Read this once before running anything new.

## Pre-flight checklist

Before any state-changing command:

1. **Confirm the homeserver URL** in `~/.config/matrix/config.json` — the wrong host with the right script wipes the wrong server.
2. **Confirm the user/room/space ID** you typed. Matrix IDs are similar; copy/paste them and read them back.
3. **Run any read-only script first** to verify the target exists:
   - `uv run …/synapse-user-rooms.py '@user:server'`
   - `uv run …/synapse-room-member-flow.py '!room:server'`
4. For destructive operations, **dry-run by hand**: print the planned action to stdout (`echo`, `python3 -c 'print(…)'`) and ask the operator to confirm before invoking the script.

## Per-script risks

### `synapse-deactivate-user.py`

- Calls `POST /_synapse/admin/v1/deactivate/{user_id}`.
- The user **cannot log in again**, all access tokens are revoked, the user is **left from every joined room**.
- With `--erase`, message bodies are also redacted (GDPR right-to-erasure).
- Not reversible without a database operation by a homeserver operator.
- The script prints the user's profile + joined rooms before and after, and refuses to run non-interactively without `--yes`.
- **Erasing later works.** An account that is already deactivated can still be erased: the same call with `{"erase": true}` succeeds, and `GET /_synapse/admin/v2/users/{user_id}` then shows `"erased": true` (measured on Synapse 1.165.0). To find the candidates, call `GET /_synapse/admin/v2/users?deactivated=true`: it returns active and deactivated accounts together, so keep only the entries with `"deactivated": true`, and repeat the call with `from=<next_token>` until the response has no `next_token`.
- Deactivation leaves the account's entry in every room's `m.room.power_levels`. See [Editing power levels](#editing-power-levels) before cleaning those up.

### `synapse-migrate-room.py`

The hardening pipeline is **partially irreversible**:

| Step | Reversible? |
|------|-------------|
| Add to space | yes — remove the `m.space.child` event |
| Force-join the caller | yes — leave the room |
| Promote to PL 100 | yes — restored at the end of the pipeline |
| Switch `public` → `restricted` | yes — change `m.room.join_rules` back |
| Enable encryption | **no** — Megolm cannot be turned off |

The room version must be > 9 for `restricted` joins; otherwise the script prints a red ❌ for that step. Switching to `restricted` removes discoverability for users not in the parent space.

Like `synapse-deactivate-user.py`, the script reads the room's current state, prints the steps it would take — marking the encryption step as one that cannot be undone — and then asks. `--yes` skips the question and is required without a terminal. The question comes before the first write, so aborting leaves the room untouched.

### `synapse-make-admin.py` / `synapse-join-room.py`

- Only works while *some* existing admin is still in the room (Synapse refuses otherwise).
- If the original owner has already left, the room is **unrecoverable** through this tool — Synapse explicitly forbids re-creating admin from outside.
- **Taking admin in a non-public room you are not a member of: `make-admin` first, then join as yourself.** `synapse-join-room.py` (`POST /v1/join`) fails with `M_FORBIDDEN … not in room` there, because for a room that is not public Synapse sends the invite as the calling server admin, who would have to be in the room. `synapse-make-admin.py` succeeds (prints `{}`): Synapse writes the power-level change and then the invite *as the highest-ranked local user who is joined*, so the target gets that user's level (100 only if that user has 100) and an invite. Accept the invite through the Client-Server API with your own token (`POST /_matrix/client/v3/rooms/{room_id}/join`), then read `m.room.power_levels` before any write that needs a level — the `{}` response is the same for an already-joined, a public and an invited user, and re-running the call cannot raise the level above that local user's.
- **An HTTP 429 does not mean nothing happened.** Synapse writes the power-level change before it sends the invite. When the invite hits the rate limit (`M_LIMIT_EXCEEDED`), the call answers 429: the target user's power-level entry is already in the room, and the invite was not sent. After a 429, read `m.room.power_levels` before you retry or move on. Remove an unwanted entry only if it is your own or below your own level (see [Editing power levels](#editing-power-levels)), and repeat the call after `retry_after_ms` if the target still needs the invite. In a bulk run on Synapse 1.165.0 the limit came after about 25 invites, with a `retry_after_ms` of about 300000 (5 minutes): wait for `retry_after_ms` from the 429 response body instead of retrying at once. `synapse-make-admin.py` does not print that field (it prints `error`, `errcode` and `status` only), so after a 429 from the script, wait at least those 5 minutes or call the endpoint directly to read the value.

### Editing power levels

- **You cannot change or remove another user's entry at your own level or above.** The Matrix authorization rules reject a change to, or removal of, another user's `users` entry whose current value is at least the sender's level, and Synapse answers 403. Your own entry is exempt. A PL 100 admin therefore cannot remove the PL 100 entry of another account, deactivated or not. A room upgrade does not drop it either, because Synapse copies the `users` map into the new room. Only a sender with a higher level can remove it (in room version 12, a room creator). A bulk cleanup of deactivated accounts removes only those of their entries that are below your own level, and sends every other key and entry of the object back unchanged.
- **A PL 100 entry does not make someone an admin today.** Before you name a room's admins, or decide that a room still has one, take every user whose effective level is 100 or above: the user's `users` entry, or `users_default` when there is none, and in a room without `m.room.power_levels` the creator at 100. In room version 12, add the room creators (the sender of `m.room.create` and its `additional_creators`), who are not listed in `users`. Then keep only those whose `m.room.member` membership is `join` and, for a local user, whose account is not deactivated (`GET /_synapse/admin/v2/users/{user_id}`; it answers 400 for a remote user, so the `join` membership is the only check there). A deactivated account has left every room but keeps its power-level entry.

### `synapse-search.py`

- Read-only on the API. Risk is **misinterpretation**: only **unencrypted** messages are indexed. An empty result on an E2EE room means "search saw nothing", not "the user did not say anything". Use Element / a real client when you need plaintext from an encrypted room.

### `synapse-fetch-rooms.py`

- Read-only, but the resulting `rooms.json` contains user IDs, room names, power levels and join policies for **every** indexed room.
- **Never commit it** — the skill's `.gitignore` does not cover the working directory the script is run in.
- Treat the file the same as the admin token.

## Token hygiene

- The admin token is equivalent to root on the homeserver. Store it only in `~/.config/matrix/config.json` (or a secret manager that writes that file at startup).
- Rotate it after onboarding/offboarding any user who had file-system access to a host that ran these scripts.
- If you publish a Docker image (e.g. the graph dashboard from `room-graph-pipeline.md`), pass the token via `--secret`, never via `ENV` or build args.
