<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: Netresearch DTT GmbH -->

# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

For the canonical narrative version of each release (rewritten after CI publishes the auto-generated notes), see the matching entry on the [releases page](https://github.com/netresearch/matrix-skill/releases).

## [Unreleased]

## [6.0.1] - 2026-11-28

### Fixed

- matrix-administration and `matrix-doctor.py` no longer request `//_synapse/…` and `//_matrix/…` when the homeserver ends with "/", as the matrix-e2ee-cli session writes it (`https://matrix.example.org/`); a proxy that routes only `/_matrix` and `/_synapse` would otherwise refuse those requests ([#237](https://github.com/netresearch/matrix-skill/pull/237))

## [6.0.0] - 2026-11-28

### Upgrading from 5.0

- Breaking: the skill logs in once, with the matrix-e2ee-cli session (`matrix-e2ee-setup.py`). `matrix-send.py`, `matrix-read.py`, `matrix-edit.py`, `matrix-rooms.py`, `matrix-resolve.py`, `matrix-create-room.py`, `matrix-invite.py` and `matrix-power-level.py` run matrix-e2ee-cli instead of sending HTTP requests with the config's token, so `access_token`, `access_token_file` and `MATRIX_ACCESS_TOKEN` are no longer read by any script. A setup that has only an `access_token` and no E2EE device has to run `matrix-e2ee-setup.py` first; then remove the `access_token` from `config.json` (`matrix-doctor.py` warns while it is there, and names the skill's device when the token is that device's own) ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: matrix-administration no longer reads `access_token`, `access_token_file` or `MATRIX_ACCESS_TOKEN`. Its token comes from `MATRIX_ADMIN_TOKEN`, `admin_token_file` or `admin_token`, else from the access token of the matrix-e2ee-cli session, which is sent to the homeserver recorded in that session and works only when that account is a server admin. A session without a homeserver counts as absent; its token is never sent to config.json's homeserver. A set admin token still wins, even a dead one. Move a server-admin token kept in `access_token` to `admin_token` ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: a `matrix-watchd.py` started with matrix-e2ee-cli 0.3.0 answers the new requests (`rooms`, `resolve`, `create-room`, `invite`, `power-level`, `send --plaintext`) with "unknown op", and the commands then stop instead of taking the direct path; that includes every lookup of a short room name. `matrix-read.py` and `matrix-read-e2ee.py` also go through the daemon while it runs (its `read` request, new in matrix-e2ee-cli 0.4.0), so they too need a daemon started from 0.4.0. Run `matrix-watchd.py --stop` and `--start` after the upgrade ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: `matrix-send.py`, `matrix-read.py`, `matrix-edit.py`, `matrix-rooms.py`, `matrix-resolve.py`, `matrix-create-room.py`, `matrix-invite.py` and `matrix-power-level.py` sent plain HTTP requests before and now need the matrix-e2ee-cli binary, downloaded on first use. Release builds exist for Linux on x86_64 and aarch64, macOS on x86_64 and aarch64 (Apple silicon), and Windows on x86_64 (`_lib/cli_release.json`); on any other platform build matrix-e2ee-cli yourself and set `MATRIX_E2EE_CLI` to that binary ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: `matrix-send.py --format text` exits 2 with an error instead of sending, because matrix-e2ee-cli always renders Markdown; drop the option ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: `matrix-invite.py` and `matrix-power-level.py --set` refuse a room name that matches only partially, like the other commands that write; pass the exact name, the full alias or the room ID ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: `matrix-send.py '#alias:server'` with an alias that does not resolve is an error; version 5.0.0 then looked the room up by the alias's local part. Pass a resolvable alias, the room ID or the name ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: `--debug` of `matrix-send.py`, `matrix-edit.py`, `matrix-invite.py`, `matrix-create-room.py` and `matrix-power-level.py` printed how the room and the request were resolved; it is now accepted and ignored, and `matrix-rooms.py`, `matrix-resolve.py` and `matrix-read.py` accept it too ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: a short room name (`ops`, `#ops`) without a matrix-e2ee-cli session stops the command with a hint to run `matrix-e2ee-setup.py`; version 5.0.0's E2EE scripts passed it on to the CLI unchanged. On a machine with a matrix-nio device the takeover runs first and creates the session, so the name is looked up after it ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- Breaking: `matrix-doctor.py` exits 1, also with `--json`, when the matrix-e2ee-cli session is missing or the homeserver rejects it, because every script needs that session now; an unchecked session (`--offline`, a pending takeover) still fails nothing ([#235](https://github.com/netresearch/matrix-skill/pull/235))

### Added

- `matrix-send.py --plaintext` and `matrix-send-e2ee.py --plaintext` send one message unencrypted, also in an encrypted room (matrix-e2ee-cli's `send --plaintext`, which warns on stderr; `--json` reports `"encrypted": false`). The homeserver and everyone who joins later can read that message: it is meant for a bot that cannot decrypt, such as a matrix-hookshot bridge without encryption, whose `!hookshot webhook <name>` command the hookshot guide now sends this way. Not combinable with `--trust-unverified-devices` ([#235](https://github.com/netresearch/matrix-skill/pull/235))

### Changed

- A short room name is looked up in the list `matrix-e2ee-cli rooms --json` prints (from the CLI's store, or from the watch daemon while it runs) instead of two or three HTTP requests per joined room, in the order of version 4. For `matrix-send.py`, `matrix-read.py`, `matrix-edit.py`, `matrix-invite.py` and `matrix-power-level.py`, which used `find_room_by_name` in version 5.0.0, that order differs: a single exact name now wins even when another room's name contains it (version 5.0.0 refused `test` beside `test-archive` for a room without alias), and several rooms with the same alias name are refused instead of taking the first. A listing that fails, or a warning that the members of a room could not be read, stops the command as a failed request did ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- `matrix-rooms.py`, `matrix-resolve.py`, `matrix-create-room.py`, `matrix-invite.py` and `matrix-power-level.py` keep their usage and arguments and pass the output of matrix-e2ee-cli's `rooms`, `resolve`, `create-room`, `invite` and `power-level` through. A room is created unencrypted unless the homeserver's defaults encrypt it, as before ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- `matrix-send.py`, `matrix-read.py` and `matrix-edit.py` keep their options and run the CLI's `send`, `read` and `edit`: encrypted in an encrypted room, unencrypted in an unencrypted one. `matrix-read.py` prints the messages newest first in the format of `matrix-read-e2ee.py`, decrypted where the device holds the keys. `matrix-edit.py` edits only your own messages ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- `matrix-doctor.py` checks `admin_token` only; a leftover `access_token` gets a warning row and is never sent ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- `matrix-send.py` and `matrix-send-e2ee.py` take an exact room name that starts with "-" (`matrix-send.py -- -ops hello`): it is looked up first and only the room ID reaches matrix-e2ee-cli. Version 5.0.0's `matrix-send-e2ee.py` refused such a name ([#235](https://github.com/netresearch/matrix-skill/pull/235))
- The pinned matrix-e2ee-cli is 0.4.0 (`_lib/cli_release.json`), which adds `rooms`, `resolve`, `create-room`, `invite`, `power-level`, `send --plaintext` and reads through the watch daemon ([#235](https://github.com/netresearch/matrix-skill/pull/235))

### Removed

- The HTTP room helpers of `_lib/rooms.py` (`list_joined_rooms`, `find_room_by_name`, `find_direct_room`, `resolve_room_alias`, `get_room_info`, `resolve_room_cli`), `load_config` of `_lib/config.py`, and the strict mode, timeout and `path_segment` of `_lib/http.py`, which only `matrix-doctor.py` still uses ([#235](https://github.com/netresearch/matrix-skill/pull/235))

## [5.0.0] - 2026-11-27

### Upgrading from 4.4

- The E2EE scripts run [matrix-e2ee-cli](https://github.com/netresearch/matrix-e2ee-cli) instead of matrix-nio. The first E2EE command on a machine that has the matrix-nio store (`~/.local/share/matrix-skill/store`) and no matrix-e2ee-cli session copies that store to an owner-only `store.backup-<time>` beside it, then takes the device over with `migrate-nio`: device id, identity keys, verification and room keys stay. Stop a running `matrix-watchd.py` of the old version first; while it holds the store, the command stops and says so. Afterwards run `matrix-key-backup.py --import-keys` once (it restores the keys of joined rooms only; after rejoining a room, run it again), keep the old store until the takeover has succeeded and the new device works, then delete it yourself if you like (never with `matrix-e2ee-cli.py logout`, which ends the device on the server), and do not run an older version of the skill on the same machine ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-e2ee-verify.py --request` and `--listen` ask on the terminal whether the emoji match; without a terminal (an agent) use `matrix-e2ee-cli.py verify --listen --hand-over` and `verify --confirm TOKEN` after the person compared the emoji (`references/e2ee-guide.md`) ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-react.py` and `matrix-redact.py` run matrix-e2ee-cli's `react` and `redact` with the skill's E2EE device; an `access_token` in the config alone no longer carries them, so set up the device with `matrix-e2ee-setup.py` first. Flags and output (`Event ID: …`, `--list`, `--json`, `--quiet`) stay ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-watch.py` follows the logs of the new daemon, so restart `matrix-watchd.py` after the upgrade; its ROOM is a room ID or the alias or name as written in `watch_rooms` ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- A room given by short name may need its ID or full alias now: when the name matches several rooms the command stops instead of picking one. The lookup reads every joined room (two or three requests each) before the command runs, so on an account in many rooms pass the room ID ([#233](https://github.com/netresearch/matrix-skill/pull/233))

### Added

- `_lib/cli.py` downloads the matrix-e2ee-cli release binary for the platform (Linux and macOS on x86_64 and arm64, Windows on x86_64) into `<data dir>/matrix-skill/cli/<version>/` and checks it against the SHA-256 pinned in `_lib/cli_release.json` before every run; a download that does not match is deleted unrun. `MATRIX_E2EE_CLI=/path` uses a binary of your own. `Build/Scripts/pin-cli-release.py SHA256SUMS VERSION` writes the pin ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-e2ee-cli.py` runs any other matrix-e2ee-cli command with its arguments unchanged, for example `logout` or `verify --hand-over` ([#233](https://github.com/netresearch/matrix-skill/pull/233))

### Changed

- `matrix-send-e2ee.py`, `matrix-read-e2ee.py`, `matrix-edit-e2ee.py`, `matrix-download-e2ee.py`, `matrix-fetch-keys.py`, `matrix-e2ee-verify.py`, `matrix-e2ee-setup.py`, `matrix-key-backup.py`, `matrix-react.py`, `matrix-redact.py`, `matrix-watchd.py` and `matrix-watch.py` are stdlib wrappers that keep their names and the flags matrix-e2ee-cli can serve (the others are refused, see Removed) and run the matching matrix-e2ee-cli command. `--debug` is accepted and ignored. A secret given with `--allow-secret-argument` reaches the CLI in its environment, not on its command line. Output, including `Event ID: …` and the `--json` array of `matrix-read-e2ee.py` (its messages now also carry `decrypted`, `sender_verified` and `room_encrypted`), is the CLI's; a failed `--json` send, edit, react or redact still prints `{"error": …}` on stdout (an invocation the wrapper refuses before the CLI runs, such as ROOM together with `--to`, exits 2 with the message on stderr only, as argparse errors did in version 4), and react adds, as version 4 did, the keys it set before the failure as `applied` and, for a removal that failed, `event_id` and `removed`; a part of the report that does not match the keys given is passed on whole in `unparsed` instead of being guessed ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-doctor.py` checks the matrix-e2ee-cli binary (`--install` downloads it) and the CLI's `session.json` instead of matrix-nio, libolm and `credentials.json` ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-e2ee-setup.py` with a session in place (also right after the takeover) shows its state instead of logging in again; `--force` replaces a dead or foreign device (`matrix-e2ee-cli login --force`). `matrix-doctor.py` and the references name `--force` where a replacement is meant ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- A failed takeover reuses the newest `store.backup-<time>` while the store's files are unchanged, and its error names every backup copy ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- A new device is named "Matrix Skill E2EE (Rust)" ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- A short room name (`ops`, or `#ops` without the server) is looked up before the CLI runs, in the order the E2EE scripts of version 4 used (alias without server, then a single exact display name, then a single partial match; `matrix-react.py` and `matrix-redact.py` follow it too and no longer refuse an exact name that another room's name contains), and only the room ID reaches matrix-e2ee-cli, whose own lookup takes the display name alone. Several matches or none stop the command, and so does a partial-only match for send, edit, react and redact, which write and therefore need an exact alias or name; room IDs and full aliases are passed on unchanged ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-key-backup.py --status --import-keys` shows the status and imports nothing, as before ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-watch.py`, and `matrix-watchd.py --status` and `--stop`, do not take a matrix-nio device over: they do not open the store. `matrix-watch.py` ends with exit code 0 on Ctrl-C while following, as before ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- `matrix-e2ee-cli.py migrate-nio` copies the store first, like the automatic takeover (a copy that fails stops it with an error, and a run that created the session is recorded even when it exits non-zero, as `--check-online` can), which now runs under `matrix-skill/takeover.lock` so that commands started together take the device over once ([#233](https://github.com/netresearch/matrix-skill/pull/233))

### Removed

- The matrix-nio and libolm dependency, and the `_lib` modules only the matrix-nio scripts used: `deps.py`, `e2ee.py`, `trust.py`, `roomlog.py`, `downloads.py`, `backup_mac.py`, `secret_input.py`, and `reactions.py`, which only the old `matrix-react.py` used ([#233](https://github.com/netresearch/matrix-skill/pull/233))
- Flags matrix-e2ee-cli has no equivalent for are refused with a message: `matrix-download-e2ee.py --overwrite`, `matrix-e2ee-verify.py --accept-from` and `matrix-e2ee-verify.py` without `--request`, `--listen` or `--list`, `matrix-e2ee-setup.py --logout` and `--purge-all` (`matrix-e2ee-cli.py logout` also ends the device on the server), `matrix-e2ee-setup.py --json` without `--status`, and `matrix-key-backup.py` without `--import-keys` or `--status`. `matrix-key-backup.py --import-keys` needs the recovery key or passphrase on every run, from `MATRIX_RECOVERY_KEY` or `MATRIX_RECOVERY_PASSPHRASE` for unattended runs, else from a prompt; the stored backup key of version 4 is not reused ([#233](https://github.com/netresearch/matrix-skill/pull/233))

## [4.4.2] - 2026-11-21

### Fixed

- `matrix-announcement` `references/image-cards.md` and `references/gallery.html`: the image-card recipe builds the Matrix transaction ID from the date and 8 bytes of `/dev/urandom` instead of `$(uuidgen)`, so the card can be sent on hosts without `uuidgen`, which the Ubuntu 26.04 release upgrade removes ([#224](https://github.com/netresearch/matrix-skill/pull/224))

## [4.4.1] - 2026-11-20

### Documentation

- `matrix-announcement` `references/threading.md`: a question or request someone has to act on goes to the main timeline with a mention, not only into a thread, and the room is checked against recent messages from other people before posting. `matrix-send-e2ee.py --mention` sets `m.mentions`, but Element draws the pill only where the localpart appears in the message text, so write `@alex` in the text and pass `--mention` as well ([#220](https://github.com/netresearch/matrix-skill/pull/220))
- `matrix-communication` `references/setup-guide.md`: new section "Element labels for instructions to people". Menu and button labels come from the client's translation files at the release tag the readers run, with the file paths for Element Web and Desktop before and after v1.12.12 and for Element X Android, and two labels that changed: "Remove this device" for signing out and "Account provider" for the homeserver ([#219](https://github.com/netresearch/matrix-skill/pull/219))

## [4.4.0] - 2026-11-18

### Added

- `matrix-react.py ROOM EVENT EMOJI [EMOJI ...]` sets several reactions in one call, in the given order, for example `▶️ 🤖` on a ticket notification. With `--replace` the removals run after the last emoji is set, and an emoji being set in the same call is never removed; one emoji keeps the previous output and JSON shape. Reaction and redaction transaction IDs carry a UUID, so several requests in one run no longer share an ID ([#217](https://github.com/netresearch/matrix-skill/pull/217))
- `matrix-read-e2ee.py --json` returns `format` and `formatted_body` next to `body` for every decrypted message that has them. A hookshot webhook message, for example, carries raw JSON in `body` while Element renders `formatted_body`; `references/command-reference.md` says to judge rendering from `formatted_body` ([#216](https://github.com/netresearch/matrix-skill/pull/216))

### Fixed

- `synapse-graph.py` hands `dot` absolute paths, so a `--dot` or `--svg` value that starts with `-` cannot be read as a `dot` option; `..` still resolves through symlinks as it did for the file that was written ([#215](https://github.com/netresearch/matrix-skill/pull/215))
- The E2EE store lock closes its lock file on every path, also when writing the process ID fails after the lock was taken ([#215](https://github.com/netresearch/matrix-skill/pull/215))

## [4.3.1] - 2026-11-12

### Fixed

- `bot_prefix` is added only once. `matrix-send-e2ee.py`, `matrix-send.py`, `matrix-edit-e2ee.py` and `matrix-edit.py` leave a message unchanged when it already opens with the prefix, or when its heading is followed by it; the prefix is compared without surrounding whitespace. An announcement that opens with 🤖 as its leading glyph, or an edit of a prefixed message, no longer reads `🤖 🤖 …` ([#205](https://github.com/netresearch/matrix-skill/pull/205))

### Documentation

- `SKILL.md` and `references/messaging-guide.md`: a ticket notification that has scrolled far back in the room, or is not in it, gets no reaction (new rule 5). To find a notification, read about the last 50 messages (`--limit 50`) instead of 400 ([#206](https://github.com/netresearch/matrix-skill/pull/206))
- `SKILL.md` and `references/messaging-guide.md`: the status reactions also go on other automated notifications whose symptom an agent works on, such as a failed build or deploy, a dependency-bot warning or a forwarded application error. ✅ means resolved or explained, 🩹 a fix waiting for review or merge, ▶️ still on it; a symptom that recurs loses ✅, and an agent that stops without a fix or an explanation removes ▶️ and keeps 🤖. The guide says how to find such a notification ([#207](https://github.com/netresearch/matrix-skill/pull/207))

## [4.3.0] - 2026-11-08

### Added

- `matrix-react.py ROOM EVENT --list` prints the account's own live reactions on an event, emoji and reaction event ID, and changes nothing; `--json` gives them as a list ([#200](https://github.com/netresearch/matrix-skill/pull/200))

### Documentation

- `references/messaging-guide.md`: `matrix-read-e2ee.py` returns room messages only, never reactions; the "Reading Reactions" section and the poll example now use `--list` and the relations endpoint, and name reactions that arrive as `m.room.encrypted` with a clear-text `m.relates_to`. The ticket-notification rules gain a fourth: before reporting done, compare each status reaction with the live ticket, and a ticket someone else reopened loses ✅ and carries no status until one applies again ([#200](https://github.com/netresearch/matrix-skill/pull/200))

## [4.2.0] - 2026-11-08

### Added

- `matrix-react.py --replace OLD ...` swaps a reaction in one call: it sends the new reaction first, then redacts the account's own old ones; a failed send leaves the old reaction in place, and a reaction the account already set is not sent again. `matrix-react.py --remove` redacts the account's own reaction with that emoji. Both find the account's reactions on the server through the relations endpoint, so no caller has to keep a reaction's event id; plain use is unchanged and makes no lookup ([#197](https://github.com/netresearch/matrix-skill/pull/197))

### Documentation

- `references/messaging-guide.md`: 🩹 (MR/PR handed over) in the reaction table, and a section on reactions on ticket notifications — one status reaction (▶️ working, 🩹 handed over, ✅ done) plus 🤖 for "an agent works or worked on this ticket" — with the one-call swap; room IDs are recommended over room names for it, because resolving a name can take tens of seconds on an account in many rooms ([#197](https://github.com/netresearch/matrix-skill/pull/197))

## [4.1.0] - 2026-11-04

### Added

- `matrix-send-e2ee.py --to @user:server MESSAGE` sends to the existing direct chat with that person, found through the account data `m.direct`; `--to` replaces `ROOM`. It never creates a room: when there is no direct chat that both sides are still in, or more than one, the command fails and names the rooms ([#189](https://github.com/netresearch/matrix-skill/pull/189))

### Changed

- Every shipped Python script starts through `uv run` on Python 3.11 or later, from its shebang (`#!/usr/bin/env -S uv run --script`) and from every documented invocation; the `compatibility` fields name uv, and the `python3` patterns are removed from `allowed-tools`. The 13 `synapse-*.py` admin scripts gain a PEP 723 block with `requires-python = ">=3.11"` and no dependencies. `matrix-doctor.py` runs through `uv run` as well and declares no dependency, so it starts on hosts where python-olm cannot be built; its `matrix_nio` row checks `matrix-nio[e2e]<0.26` in the uv environment the E2EE scripts get and shows uv's cause line when the build fails, and with `--offline` that probe stays off the network ([#186](https://github.com/netresearch/matrix-skill/pull/186))

### Fixed

- A direct chat and any other room without a name or alias is found by the name Element shows for it — the other person's display name or user ID — in `matrix-rooms.py --search` and `--lookup` and as `ROOM` in every script, on the HTTP path, the nio path and through a running daemon. Such a room is named after its members in nio's wording ("Jane Doe", "A and B", "A, B and 3 others"), and a display name two members share is qualified with the user ID. An unnamed room no longer matches a substring of its room ID in `--search`; a full room ID still works as `ROOM` ([#194](https://github.com/netresearch/matrix-skill/pull/194))
- A `https://matrix.to/#/…` link copied from Element works as `ROOM`, including `?via=` parameters and a link to a single message ([#194](https://github.com/netresearch/matrix-skill/pull/194))
- `matrix-fetch-keys.py` resolves `ROOM` through its synced nio client like the other `*-e2ee.py` scripts, instead of through the HTTP lookup, which needs an `access_token` an E2EE setup may not have; a bare `#name` without server is still looked up as a name ([#194](https://github.com/netresearch/matrix-skill/pull/194))
- A plain room name passed to a command that a running `matrix-watchd.py` daemon serves is resolved as a name; the daemon tried every argument that is not a room ID as an alias, so room names failed through it ([#194](https://github.com/netresearch/matrix-skill/pull/194))
- A markdown link whose URL contains parentheses, such as a Jira filter ending in `currentUser()`, keeps its full URL in the `href`; the URL used to end at the first `)` ([#188](https://github.com/netresearch/matrix-skill/pull/188))

### Documentation

- `references/hookshot-integration.md`: the keys a hookshot webhook payload must carry (`text` next to `html`, optional `username`), what a payload without `text` puts into `body`, why webhook messages arrive as `m.notice` and never notify by default, how a transformation function changes that and what it needs, and that the webhook command needs `--no-prefix` when `bot_prefix` is set. It corrects two earlier claims: the raw `body` follows from a missing `text`, and the bold prefix comes from the payload's `username`, not the hook name ([#193](https://github.com/netresearch/matrix-skill/pull/193))
- `references/command-reference.md` names the plaintext bot command in an encrypted room on a bridge without encryption support as the one exception to the E2EE-first rule, and `--no-prefix` for bot commands when `bot_prefix` is set ([#193](https://github.com/netresearch/matrix-skill/pull/193))
- `matrix-administration/references/safety-guide.md`: how to take admin in a non-public room, where `synapse-join-room.py` fails with `M_FORBIDDEN` and `synapse-make-admin.py` grants the level and invites, which is then accepted through the client join endpoint ([#193](https://github.com/netresearch/matrix-skill/pull/193))

## [4.0.0] - 2026-10-21

### Breaking

- Python 3.10 is no longer supported. The PEP 723 headers of the scripts declare `requires-python = ">=3.11"`, the `compatibility` fields of `matrix-communication` and `matrix-administration` name Python 3.11, and the standard-library admin scripts run with plain `python3` need 3.11 as well, because they use `datetime.UTC` ([#177](https://github.com/netresearch/matrix-skill/pull/177))

### Added

- Tokens can be kept out of `config.json`. Each script takes `access_token` / `admin_token` from `MATRIX_ACCESS_TOKEN` / `MATRIX_ADMIN_TOKEN` in the environment, then from the file named by `access_token_file` / `admin_token_file` (relative to the config directory), then from the inline value, which keeps working unchanged. A missing, unreadable or empty token file stops the script with a message naming the file, never its content. `matrix-doctor.py` checks the token the scripts will send ([#165](https://github.com/netresearch/matrix-skill/pull/165))

### Fixed

- A script resolves only the token it sends: a broken `access_token_file` no longer stops admin commands that have a working `MATRIX_ADMIN_TOKEN`, an unreadable `admin_token_file` no longer stops chat commands, and admin commands that need no admin credential resolve no token. Admin scripts fall back to `access_token` only when no admin token is found ([#165](https://github.com/netresearch/matrix-skill/pull/165))
- When `matrix-doctor.py` advises replacing a stale or rejected token, it names every token source: the environment variables, the token file and `config.json` ([#165](https://github.com/netresearch/matrix-skill/pull/165))

## [3.1.9] - 2026-10-06

### Security

- The skill's data directory (`matrix-skill/`, its `store/` and `rooms/`) is owner-only (`0700`), also when an older version created it; `credentials.json`, `backup_key.json` and the verification emoji file are created with mode `0600` and never through a symlink. The verification emojis move from a fixed file in `/tmp` to `verification_emojis.txt` in the data directory
- Encrypted sends, edits and reactions share the room key with verified devices only; a device nio stores as "ignored" (as the daemon of 3.1.8 and older did) counts as unverified. A room with unverified devices is refused with a list of them; `--trust-unverified-devices` (`matrix-send-e2ee.py`, `matrix-edit-e2ee.py`, `matrix-react.py`, passed on to the daemon) shares that one message's key with them. Sending no longer marks devices verified
- `matrix-e2ee-verify.py` answers verification only for devices of the own account; `--accept-from USER_ID` adds another user
- The request helpers of both skills drop the `Authorization` header on a redirect to another origin
- Passwords, recovery keys and passphrases are read from the environment or a prompt; a value on the command line is refused unless `--allow-secret-argument` is given. `--recovery-key` and `--passphrase` without a value prompt
- `markdown_to_html` escapes the message text before it generates markup, and links only `http`, `https`, `mailto` and `matrix` URLs
- `synapse-graph.py` escapes every room-supplied value in node labels
- Room, user and event ids are URL-encoded in request paths
- `matrix-download-e2ee.py` keeps an existing file unless `--overwrite` is given and writes new files with mode `0600` without following a symlink
- `matrix-watchd.py --stop` signals the pid the running daemon reports on its socket, not the one in the pid file
- `matrix-key-backup.py` requires the full 8-byte MAC on every backed-up session
- `matrix-e2ee-setup.py` takes the store lock for device setup and for `--logout`, which no longer deletes store files another process has open

## [3.1.8] - 2026-09-27

### Fixed

- `matrix-announcement`, `text-templates.md`: the gate-output template no longer says `<details>` is off the Matrix allow-list and stripped by clients. `<details>`/`<summary>` are on the Matrix spec's suggested tag set and kept by Element web's sanitizer, which renders a collapsible block, so a long output may go inside `<details>` below the state line. The state, impact and next step stay outside it, and the output is still trimmed, because collapsing does not shorten the `body` fallback or the notification. Mobile client behaviour was not verified

### Documentation

- `matrix-announcement`, `html-subset.md`: `<details>` and `<summary>` are listed as allowed tags, with the rule to put the first line in `<summary>` and never hide the verdict inside it
- `matrix-communication`, `SKILL.md`: a new "Asking a colleague" section — mention once with `--mention`, then follow the room with `matrix-watch.py` (which needs `matrix-watchd.py` running; `matrix-read-e2ee.py` reads once and does not wait for a reply). No automatic repeat pings: a second ping only when the principal asks again, and any repeating pinger stops at the colleague's first reaction
- `troubleshooting.md`: the store's `credentials.json`, `access_token` and `admin_token` go stale independently, so `whoami` each copy before concluding anything about any of them; a doctor `[FAIL] token` names the label it rejected
- `troubleshooting.md` and `AGENTS.md`: a non-empty but dead `admin_token` shadows a live admin `access_token` — the `synapse-*` scripts take `admin_token` first and never try `access_token`, so every admin call returns `401`. Remove or replace the dead `admin_token` instead of reporting "no admin access"

## [3.1.7] - 2026-09-18

### Fixed

- The three `skills/*/LICENSE` symlinks are removed. They were added on 2026-01-31 pointing at the repository's `LICENSE`, and the split-licensing migration (`df89fde`, 2026-03-10) deleted that file without them — they have resolved to nothing since. The Claude marketplace importer reports one warning per skill for them. Licence terms are the root `LICENSE-MIT` and `LICENSE-CC-BY-SA-4.0`, which is where every other Netresearch skill repository keeps them; none ships a per-skill `LICENSE`. `skills/matrix-announcement/README.md` no longer lists the removed file in its structure tree, where it was annotated as pointing at `LICENSE-MIT` — which it never did

## [3.1.6] - 2026-09-16

### Documentation

- `references/synapse-admin-api.md`: a matrix-hookshot generic webhook's id is not in room state. Room state shows that a room has a generic webhook and what it is called, but nothing you can post to — no `hookId`, no URL. The id *is* the credential, since the posting URL is `<urlPrefix>/<hookId>` and room state is readable by every member. Undocumented, the missing field reads as a broken bridge, and both obvious next guesses are wrong: "no database configured" does not imply the id is therefore in room state (on a hookshot whose `config.yml` had no database or storage section it was still unreadable from Matrix), and asking the bot is a write visible to every member of a shared room. The section names the three places to look, cheapest first, including the non-obvious one — trace the sender, because whatever already posts to that room holds the full URL. The webhook-minting step is attributed to hookshot's documentation and marked untried

## [3.1.5] - 2026-09-12

### Fixed

- `matrix-doctor.py`: a rejected config token is no longer answered with "mint a new token" when the credentials store holds a credential the homeserver just confirmed. That case is a stale config entry, and the old advice sent the reader to re-authenticate something that was not broken — `troubleshooting.md` has said so since 3.1.x while the tool said the opposite. `check_e2ee_setup` now runs first and its verdict is passed to `check_token` as `store_ok`, where it changes the remedy and never the verdict: a dead config token stays a failure, because the two credentials serve different scripts. Reported in the 2026-W36 window as "both Matrix tokens on this box are rejected" and parked as a blocker, with a working credential in the store the whole time
- `matrix-doctor.py`: the ambient `matrix-nio` check is no longer **critical**. All ten E2EE-capable scripts declare `matrix-nio[e2e]` as a PEP 723 inline dependency and run under `uv run`, which resolves it per script, so nio in the interpreter running the doctor is a convenience. Reporting its absence as a broken setup — and exiting non-zero — sent the reader to fix something that was not in the way

### Documentation

- `troubleshooting.md`: a dead watcher is re-armed in the same turn it is discovered, or that turn says plainly that the room is no longer being read. "I will restart it" is neither ending. One session broadcast into rooms it had stopped listening to for nine hours after its only watcher died on its first event; nothing looked wrong, because a watcher that emits nothing and a quiet room produce the same empty log
- `matrix-announcement`, `threading.md`: a maintenance window gets one thread per ticket, rooted on the message that claims it, with the room's flat level carrying only what is true of the whole window. Three tickets in one flat timeline interleave, and a reader who cares about one of them has to reconstruct which line belongs to which at the moment they are least able to
- `matrix-announcement`, `threading.md`: a new Timestamps section — an absolute time carries the zone it was measured in, and a message quoting a log says which zone that log used. A window spans a DST boundary twice a year, its operators sit in more than one offset, and the quoted logs are often in a third, so a bare `21:20` is guessed at wrongly in exactly the situation the message exists for

## [3.1.4] - 2026-09-11

### Documentation

- `matrix-communication`: reading a room's history without the E2EE store — the plain `/messages` endpoint, which works beside a running `matrix-watchd`
- `matrix-communication`: what a hookshot message looks like when it is parsed — `formatted_body` vs the raw `body`, the name prefix, the `matrix.to` actor, the shared `(?)` help link, entity glyphs

## [3.1.3] - 2026-09-03

### Changed

- The shipped scripts are declared in `allowed-tools`, not the interpreter

### Fixed

- `matrix-administration`: corrected what the minted token is bound to

### Documentation

- `matrix-administration`: minting and diagnosing service tokens;
  `admin_request`'s token resolution quoted verbatim; the invisibility claim
  bounded and the probe trap named
- `matrix-announcement`: a maintenance-progress template, from a window that had none
- `troubleshooting`: backfill after a watcher gap; a store that "cannot be
  opened" is a backend mismatch
- Output escaping, and two limits on the recovery recipe

## [3.1.2] - 2026-08-27

### Fixed

- AGENTS.md kept under the 150-line index limit

### Documentation

- matrix-communication and matrix-announcement SKILL.md brought under the word cap

## [3.1.1] - 2026-08-17

### Fixed

- The fallback install hints in `_lib/deps.py` and the macOS workaround in the
  setup guide now pin `matrix-nio[e2e]<0.26` like the nine E2EE scripts and the
  doctor already did. Following the unpinned hints landed on 0.26/vodozemac, and
  the next `uv run` script then failed to open the store ([#109]).
- The backend-mismatch hint names the likely store rewriter: a script copy from
  an older skill version whose unpinned dependency resolves the newest
  matrix-nio. The generic hint had invited exactly that copy as a workaround
  ([#113]).

### Documentation

- `matrix-communication` gates multi-line sends on `matrix-announcement`, so
  structured posts get its content rules before delivery ([#110]).
- Device verification prefers `--listen`; `--request` is for the case of a
  single Element session ([#112]).

[#109]: https://github.com/netresearch/matrix-skill/issues/109
[#110]: https://github.com/netresearch/matrix-skill/issues/110
[#112]: https://github.com/netresearch/matrix-skill/issues/112
[#113]: https://github.com/netresearch/matrix-skill/issues/113

## [3.1.0] - 2026-08-13

### Documentation

- `SKILL.md` and `AGENTS.md` say how to read a room log: adjacent lines from one
  sender are adjacent events, and a reaction or redaction line names its target
  only when the daemon still holds it. Written after a summary turned four
  unrelated events into a story ([#104]).

## [3.0.0] - 2026-08-13

### Breaking

- **`synapse-migrate-room.py` asks before it changes anything** ([#102]). It read
  no state and asked no question: invoking it started a pipeline whose last step,
  enabling Megolm encryption, cannot be undone. It now reads the room's current
  state first, prints the steps it would take with the irreversible one marked,
  and stops for confirmation before the first write. `-y` / `--yes` skips the
  question, mirroring `synapse-deactivate-user.py`.

  Callers that run it from a script or a pipe now exit `2` with
  `Refusing to run non-interactively without --yes` until they pass `--yes`.
  Aborting at the prompt exits `1` and leaves the room untouched.

### Fixed

- **The room log records what a reaction reacts to and what a redaction removed**
  ([#104]). It recorded that they happened and nothing else, so a reader saw
  `reacted ✅️` and `removed a message` with no way to tell which message, or
  whether two such events were related. `matrix-watchd.py` dropped
  `ReactionEvent.reacts_to`, `RedactionEvent.redacts` and its `reason`; records
  now keep them, and the display line names the target when the daemon has it —
  `reacted ✅️ to "so bin beim RA"`. Beyond the last few hundred messages of a
  room the line falls back to its previous wording rather than printing an event
  id.

### Documentation

- README, `AGENTS.md` and `docs/ARCHITECTURE.md` describe the watch daemon, the
  `matrix-nio` pin and the store migration it forces.
- The live-awareness spec describes the relation fields a record carries and the
  window in which a target stays nameable.
- The safety guide, `SKILL.md` and `AGENTS.md` describe the confirmation gate
  both destructive `synapse-*` scripts now have.
- `skills/matrix-communication/README.md` points at the two license files that
  exist; the `LICENSE` it linked never did.

[#102]: https://github.com/netresearch/matrix-skill/issues/102
[#104]: https://github.com/netresearch/matrix-skill/issues/104

## [2.0.0] - 2026-08-13

### Breaking

- **`matrix-nio` is pinned below 0.26, and the pin is tied to the E2EE store.**
  0.26 sends the SAS commitment as a hex digest where 0.25 sent unpadded base64,
  so Element rejects every verification before it renders emoji
  ([matrix-nio#570](https://github.com/matrix-nio/matrix-nio/issues/570)). The
  two releases also use different crypto backends and write incompatible stores:
  opening one with the other fails as `OlmAccountError: BAD_ACCOUNT_KEY`, which
  names a key that was never the problem. An installation whose store was
  written by 0.26 must recreate it — the store cannot be migrated:

  ```bash
  matrix-e2ee-setup.py --logout && matrix-e2ee-setup.py
  matrix-key-backup.py --import-keys
  matrix-e2ee-verify.py --request DEVICE
  ```

- **Every path that opens the store now takes an exclusive lock.** Commands that
  previously ran beside each other, or beside the daemon, now wait and then
  refuse with the holder's pid. That is the point: two nio processes on one
  store corrupt it, and until now nothing stopped them. Commands routed through
  the daemon — send, react, redact, edit — keep working while it runs.

- **`matrix-e2ee-setup.py --logout` deletes only its own device's store files.**
  It globbed `*.db` and `*_devices` across the shared store directory, so
  logging one device out destroyed the megolm history of every other. Use
  `--purge-all` for the old behaviour.

### Added

- **Live room awareness.** `matrix-watchd.py` holds the E2EE store, syncs,
  decrypts and appends every event of a watched room to
  `rooms/<slug>.jsonl`; `matrix-watch.py` follows that log without touching the
  store, so any number of readers can run at once. Send, react, redact and edit
  route through the daemon's Unix socket when it is running and fall back to the
  direct path when it is not — no new flags, no second way to send a message.
  Rooms come from `watch_rooms` in the config. Design and plan in
  `docs/specs/` and `docs/exec-plans/completed/`.
- **Real mentions.** `--mention '@user:server'` (repeatable) and `--mention-room`
  set `m.mentions` (MSC3952), which is what notifies a modern client; a plain
  `@name` only ever matched the legacy push rule on an exact localpart. The pill
  goes into the HTML body, the plain body keeps the bare name.
- **A governance section in `SKILL.md`** on who turns the agent's function on,
  off or wider, and what a third party in a room may and may not decide.
- **A CI job that runs the unit tests.** They existed and nothing executed them.

### Fixed

- **`matrix-key-backup.py --import-keys` imported nothing.** It decrypted every
  session, discarded it, and counted it as imported. Three further defects sat
  in front of that: the AES-CBC IV was read off the ciphertext instead of the
  HKDF output, the MAC check rejected every backup written by a libolm client,
  and the backup key the script itself stores "for future use" had no code path
  that read it back.
- **`matrix-doctor.py` verified only the first token it found** and never asked
  the homeserver about the E2EE credential at all, so a deleted device reported
  `[OK] e2ee_setup` while every E2EE call failed with `Room not found`.
- **A fresh device could not verify.** nio cannot build a verification for a
  device it has no keys for, and the resulting error named the transaction
  rather than the missing device.
- **`self` in the event log marked the account, not the device.** An agent and
  the person it works for share one account, so the flag was true for both —
  useless for the one thing it exists for.
- **The E2EE guide recommended reusing a running client's access token.** That
  hijacks the client's device and breaks decryption in it, silently.

### Changed

- The event log renders an unknown display name as the localpart rather than the
  whole MXID, and the daemon remembers a name once it has seen it.
- `ruff` in `.pre-commit-config.yaml` matches the version CI runs.

## [1.28.0] - 2026-08-08

### Fixed

- **`matrix-doctor.py` reported a healthy setup for a token the homeserver
  rejects.** `check_config` only proved that `config.json` exists, parses, and
  carries `homeserver` and `user_id` — it never asked the homeserver anything, so
  an expired or revoked token still produced `[OK] config` and `All checks
  passed! Matrix Skill is ready to use.` while every authenticated call returned
  HTTP 401 `M_UNKNOWN_TOKEN`. A green doctor beside a 401 sends you looking for
  the problem everywhere except at the credential; worse, when the doctor's
  verdict stands in as evidence that something is fine, a dead token reads as
  "nothing to see" instead of "could not verify".

  A new `token` row asks `GET /_matrix/client/v3/account/whoami` and reports
  three states: accepted (and belonging to the configured `user_id`), rejected,
  or not verified. Not-verified renders as `[??]`, never `OK` — no token in the
  config is normal for E2EE use, `--offline` skips the call, and an unreachable
  homeserver is a missing answer. The summary line now names what it could not
  verify instead of claiming everything passed.

### Added

- **`matrix-doctor.py --offline`** skips the token check's homeserver call for
  air-gapped or CI runs; the row then reads "not verified" rather than OK.

## [1.27.1] - 2026-07-26

### Added

- matrix-communication: `references/hookshot-integration.md` — documents provisioning webhooks via the matrix-hookshot bridge bot (invite, promote to moderator, `!hookshot webhook <name>` command, retrieving the secret URL from the bot's admin DM), discovered via live testing ([#61](https://github.com/netresearch/matrix-skill/pull/61)).

## [1.27.0] - 2026-07-26

### Added

- matrix-communication: room management — `matrix-create-room.py` (create, with optional alias/topic/initial invites), `matrix-invite.py`, and `matrix-power-level.py` (`--show`/`--get`/`--set`, GET-modify-PUT against `m.room.power_levels`) ([#59](https://github.com/netresearch/matrix-skill/pull/59)).

## [1.25.4] - 2026-07-13

### Fixed

- matrix-announcement: resolve the cross-skill script path in SKILL.md ([#53](https://github.com/netresearch/matrix-skill/pull/53)).

### Documentation

- matrix-communication: `no-editorializing.md` now points at the canonical copy ([#54](https://github.com/netresearch/matrix-skill/pull/54)).
- matrix-announcement: trimmed SKILL.md generic bloat to meet the 500-word cap ([#53](https://github.com/netresearch/matrix-skill/pull/53)).

## [1.25.3] - 2026-07-01

### Documentation

- matrix-communication, matrix-announcement: added a "no editorializing" rule for messages and announcements — state what changed, not how good it is ([#51](https://github.com/netresearch/matrix-skill/pull/51)).

## [1.25.2] - 2026-06-27

### Fixed

- matrix-communication: E2EE own-device delivery and verification — don't report verification success on a MAC mismatch, and fetch room keys in `--listen` ([#47](https://github.com/netresearch/matrix-skill/pull/47), [#48](https://github.com/netresearch/matrix-skill/pull/48)).

### Documentation

- matrix-communication: gate E2EE device trust strictly on verification, with matrix-nio API notes ([#49](https://github.com/netresearch/matrix-skill/pull/49)).

## [1.25.1] - 2026-06-18

### Fixed

- matrix-communication: corrected misleading `brew install libolm` guidance in the setup guide and `_lib/deps.py` runtime error — `python-olm` has no macOS wheel and statically links its own bundled `libolm`, so Homebrew's library is never used. Documented the macOS 26 (Tahoe) / Apple Clang 17 build failure, a community-reported build-from-source workaround (GCC + `CMAKE_POLICY_VERSION_MINIMUM`), and the upstream status (libolm deprecated; vodozemac migration in `matrix-nio` PR [#555](https://github.com/matrix-nio/matrix-nio/pull/555)) ([#43](https://github.com/netresearch/matrix-skill/issues/43))

### Documentation

- matrix-administration: documented that room IDs may be passed without the `:server` suffix, and added the Synapse admin messages endpoint to the admin-API reference ([#45](https://github.com/netresearch/matrix-skill/pull/45)).

## [1.25.0] - 2026-06-10

### Added

- matrix-announcement: entity-linking rules (every issue key linked, versions link to their release page, MRs/PRs in `project/path!N` / `org/repo#N` notation) and one-item-per-line status-update layout ([#41](https://github.com/netresearch/matrix-skill/pull/41))

### Fixed

- matrix-communication: `[Unable to decrypt]` guidance now recommends `matrix-fetch-keys.py` first — resolves the common missing-room-keys case without a recovery key ([#41](https://github.com/netresearch/matrix-skill/pull/41))

## [1.24.0] - 2026-05-28

### Added

### Changed

### Fixed

### Removed

## [1.23.0] - 2026-05-15

### Added

- Ship as npm package via `@netresearch/agent-skill-coordinator` ([#37](https://github.com/netresearch/matrix-skill/pull/37))

### Fixed

- Declare both matrix skills in `aiAgentSkill` / `extra.ai-agent-skill`; include `.claude-plugin/plugin.json` in the npm tarball ([#37](https://github.com/netresearch/matrix-skill/pull/37))
## [1.22.0] - 2026-04-29

### Added

- **`matrix-announcement` skill** — third skill in the plugin, alongside `matrix-communication` (transport) and `matrix-administration` (Synapse ops). Content guidance for composing scannable, structured Matrix room announcements: HTML subset clients render, type-tag system (`Release` / `Patch` / `Heads-up` / `Digest` / `Postmortem` / `RFC` / `New skill`), glyph rules, `m.text` vs `m.notice` choice, and when to render an HTML card to PNG. Ships seven references, three rendered HTML card templates (1200×630 / 1200×1500 / 1200×900), 12 evals, and a visual gallery. No scripts. ([#31](https://github.com/netresearch/matrix-skill/pull/31))
- **`--notice` flag** on `matrix-send-e2ee.py` and `matrix-send.py` — sends `m.notice` instead of `m.text`, mutually exclusive with `--emote`. msgtype precedence: `notice > emote > text`. Closes the gap the announcement skill recommended but the transport scripts didn't support. ([#32](https://github.com/netresearch/matrix-skill/pull/32))

### Changed

- `matrix-send-e2ee.py` and `matrix-send.py`: `--emote` and `--notice` are now grouped via `argparse.add_mutually_exclusive_group`. The `send_message_e2ee()` and `send_message()` functions gained a `notice: bool = False` keyword parameter.
- `matrix-communication` quick-reference, `messaging-guide.md`, and the root `AGENTS.md` cheat-sheet updated to document `--notice`.
- `matrix-announcement/references/image-cards.md`: corrected guidance — `m.notice` is text-only; for an image announcement, send the card as `m.image` and a follow-up notice-flavour text message (msgtype `m.notice`, sent via `matrix-send-e2ee.py … --notice`) rather than trying to flag the image event itself as `m.notice`.

## [1.21.1] - 2026-04-29

Maintenance release: `matrix-administration` script harness improvements (10 → 18 checks), CI compatibility fixes, formatter robustness for pre-wrapped links and emphasis flanking.

## [1.21.0] - 2026-04-26

Quality overhaul of `matrix-administration`: 95% faster E2EE operations, 28 evals, expanded harness, full-text formatter improvements.

## [1.20.1] - 2026-04-22

Security patch: URL scheme validation before `urllib.request.urlopen` in `matrix-administration`.

## [1.20.0] - 2026-04-16

Added the **`matrix-administration` skill** — Synapse server operations (snapshot rooms, rate room health, render Graphviz map, force-join, promote, harden, deactivate, search history). Stdlib-only Python.

---

Older releases (before this changelog was introduced) are documented on the [releases page](https://github.com/netresearch/matrix-skill/releases).

[Unreleased]: https://github.com/netresearch/matrix-skill/compare/v6.0.1...HEAD
[6.0.1]: https://github.com/netresearch/matrix-skill/compare/v6.0.0...v6.0.1
[6.0.0]: https://github.com/netresearch/matrix-skill/compare/v5.0.0...v6.0.0
[5.0.0]: https://github.com/netresearch/matrix-skill/compare/v4.4.2...v5.0.0
[4.4.2]: https://github.com/netresearch/matrix-skill/compare/v4.4.1...v4.4.2
[4.4.1]: https://github.com/netresearch/matrix-skill/compare/v4.4.0...v4.4.1
[4.4.0]: https://github.com/netresearch/matrix-skill/compare/v4.3.1...v4.4.0
[4.3.1]: https://github.com/netresearch/matrix-skill/compare/v4.3.0...v4.3.1
[4.3.0]: https://github.com/netresearch/matrix-skill/compare/v4.2.0...v4.3.0
[4.2.0]: https://github.com/netresearch/matrix-skill/compare/v4.1.0...v4.2.0
[4.1.0]: https://github.com/netresearch/matrix-skill/compare/v4.0.0...v4.1.0
[4.0.0]: https://github.com/netresearch/matrix-skill/compare/v3.1.9...v4.0.0
[3.1.9]: https://github.com/netresearch/matrix-skill/compare/v3.1.8...v3.1.9
[3.1.8]: https://github.com/netresearch/matrix-skill/compare/v3.1.7...v3.1.8
[3.1.7]: https://github.com/netresearch/matrix-skill/compare/v3.1.6...v3.1.7
[3.1.6]: https://github.com/netresearch/matrix-skill/compare/v3.1.5...v3.1.6
[3.1.5]: https://github.com/netresearch/matrix-skill/compare/v3.1.4...v3.1.5
[3.1.4]: https://github.com/netresearch/matrix-skill/compare/v3.1.3...v3.1.4
[3.1.3]: https://github.com/netresearch/matrix-skill/compare/v3.1.2...v3.1.3
[3.1.2]: https://github.com/netresearch/matrix-skill/compare/v3.1.1...v3.1.2
[3.1.1]: https://github.com/netresearch/matrix-skill/compare/v3.0.0...v3.1.1
[3.0.0]: https://github.com/netresearch/matrix-skill/compare/v2.0.0...v3.0.0
[2.0.0]: https://github.com/netresearch/matrix-skill/compare/v1.28.0...v2.0.0
[1.28.0]: https://github.com/netresearch/matrix-skill/compare/v1.27.1...v1.28.0
[1.27.1]: https://github.com/netresearch/matrix-skill/compare/v1.27.0...v1.27.1
[1.27.0]: https://github.com/netresearch/matrix-skill/compare/v1.26.0...v1.27.0
[1.25.0]: https://github.com/netresearch/matrix-skill/compare/v1.24.0...v1.25.0
[1.24.0]: https://github.com/netresearch/matrix-skill/compare/v1.23.0...v1.24.0
[1.23.0]: https://github.com/netresearch/matrix-skill/compare/v1.22.0...v1.23.0
[1.22.0]: https://github.com/netresearch/matrix-skill/compare/v1.21.1...v1.22.0
[1.21.1]: https://github.com/netresearch/matrix-skill/compare/v1.21.0...v1.21.1
[1.21.0]: https://github.com/netresearch/matrix-skill/compare/v1.20.1...v1.21.0
[1.20.1]: https://github.com/netresearch/matrix-skill/compare/v1.20.0...v1.20.1
[1.20.0]: https://github.com/netresearch/matrix-skill/compare/v1.19.0...v1.20.0
