# t_1f87a11e — load-path completion gate, live acceptance record

Date: 2026-11-30 (America/Chicago)
Card: riostack `t_1f87a11e` (deploy · bring the installed hermes-agent to the load-path completion gate)

## What is live

| item | value |
|---|---|
| install the runtime imports | `/home/jadenblack/.hermes/hermes-agent` |
| installed HEAD | `f79f67d602` — "fix(kanban): a completion claim is checked against the tree the host loads" (committed 2026-11-29 02:53:26 -0300) |
| gateway process | pid `1884734`, started 2026-11-29 03:38:13 -0300 (45 min **after** the commit) |
| worker process executing `kanban_complete` | pid `2270525` (`python3 -m agent.managed_worker`), child of `1884734`, started 2026-11-30 03:05:12 |
| module | `hermes_cli/kanban_load_path.py` present in the installed tree; imports as `/home/jadenblack/.hermes/hermes-agent/hermes_cli/kanban_load_path.py` |

## Live refusal (in-process, this worker's own `kanban_complete`)

Call: `kanban_complete(metadata={"commit": "0000000000000000000000000000000000000000"})`

Returned:

```
completion_refused: claimed 0000000000000000000000000000000000000000 is not in the tree the host
loads (/home/jadenblack/local/rio/rio.stack/.worktrees/t_1f87a11e) — no loaded tree has that commit object
```

Observed side effects:

- card stayed `running` (run 144 still open) — nothing mutated;
- `task.last_failure_error` set to the refusal text;
- a `load_path_acceptance` event with `ok=false`, `claims=[{kind: commit, value: 000…0}]`, 40 resolved roots
  (the install, 38 profile plugin trees, the card's own workspace checkout) and the recovery note
  "Nothing was mutated; the card is still in flight."

## Why this is a live proof, not code presence

The call was executed by the gateway's own worker process, which was started after the gate landed in the
install tree. The refusal text, the `load_path_acceptance` event and the untouched card state are the
pre-gate build's missing behaviour — none of them can be produced by the code the old gateway held in memory.

## Acceptance side

This card's own completion claims `f79f67d602` plus the six files the gate added, verified against the
install root (`load_path_acceptance` `ok=true`). Ordinary completions are not refused.

## Known limits (unchanged, by design)

- a modified file on an unmerged branch with **no sha claim** passes — path claims are presence + commit
  state, not content identity;
- absence refusals are skipped when the card's own checkout is not a git repo (scratch dir);
- `git cat-file -e` on an unknown sha in a `blob:none` clone blocks ~39 s on a promisor fetch; probes are
  capped at 4 s and treated as unknown on timeout.

## Upstream

PR https://github.com/NousResearch/hermes-agent/pull/161397 — fire-and-forget; no review or upkeep
obligation accepted. Local `main` is one commit ahead of its old tip and behind origin/main; no upstream
commit in that range touches the six files, so a later `hermes update` pull-rebase applies cleanly.
