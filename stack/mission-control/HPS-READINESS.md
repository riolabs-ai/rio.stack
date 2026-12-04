# HPS readiness — the mechanical definition of "stewarded"

**Status:** v1, 2026-11-30. **Layer:** `stack/mission-control`. **Check:** `tools/hps-readiness.py`.

Hermes Project Stewardship (HPS) is the layer that makes a project self-assessing: a mission, objectives
that are *measured*, a lead who can act, actors who are *registered*, and a loop that records what it
concluded. HPS's own docs (plugin v0.5.6) state the contract in prose. This file states the same contract as
**rules a script can decide**, because prose is where five of the six defects below hid: the loop ran,
reported healthy, and stewarded nothing.

A project is **ready** when every rule below is `ok`. `WARN` rows are drift that has not yet crossed the
line and never fail the run.

## 0. Why this file exists

Measured 2026-11-30 on the rio-hps install: 8 FAIL / 2 WARN across 6 enabled stewardships. Every one was
invisible to the dashboard, because each surface reported a *different* thing:

| # | silent-skip | what the surface said | what was true |
|---|---|---|---|
| 1 | zero objectives | "5 cycles completed" | every cycle could only ever record `initiatives=0` |
| 2 | lead without the toolset | "lead: alignsynch" | the recorded lead had neither the plugin nor the toolset — the *member* did |
| 3 | `dockyard_bots` empty | "Registry" and workload heat | 0 bots: no capabilities, no heat, nothing to hand off to |
| 4 | evaluations not persisted | "O1 passed, O2 passed" | `project_objective_evaluations` had 0 rows — the verdict was never on the books |
| 5 | render-time counts | "16 / 5 canonical work items" | no canonical work rows existed at all; the number was computed at render |
| 6 | credential-free evaluator | "measured 0.0" | the check needed `gh`, the evaluator runs with no credentials, so a real signal read as a real miss |

The lesson generalises: **an HPS surface that cannot be falsified by a row in the store is decoration.** The
rules below are the falsification.

## 1. The rules

| id | question | FAIL means |
|---|---|---|
| `store-present` | is the file a dockyard store? | wrong DB, or a plugin install that never initialised |
| `store-single` | does one Hermes home hold this project in exactly one store? | two stores claim one project; one is dead weight, and the app reads only one — *(WARN)* |
| `mission` | does an enabled project have a mission? | nothing to assess against; a cycle has no standard |
| `objective` | does it have ≥1 enabled objective? | every cycle is structurally `initiatives=0` |
| `evaluator-resolvable` | does a `command` objective's script exist on disk? | the objective cannot run: a missing path measures 0 forever |
| `lead` | can the recorded lead profile actually run a cycle? | the lead lacks the plugin, the `project-stewardship` toolset, or the profile dir itself |
| `bots` | is every active member a registered bot? | registry, capability matching and workload heat are empty |
| `membership` | any non-active rows? | a departed profile still counts as present, so replacement previews are no-ops |
| `evaluations-persisted` | did a completed cycle leave evaluation rows? | the loop's verdict exists only in the summary string, not in the record |
| `cycle-fresh` | when did the project last complete a cycle? | >14 d: the clock is set but nothing wakes it — *(WARN)* |

## 2. Running it

```bash
# the whole Hermes home (finds every dockyard.db, picks the live one by project count)
python3 stack/mission-control/tools/hps-readiness.py

# one store, machine-readable
python3 stack/mission-control/tools/hps-readiness.py --db ~/.hermes/profiles/rio-hps/plugin-data/hermes-dockyard/dockyard.db --json

# the checker's own proof — hermetic, builds fixtures, asserts every rule fires
python3 stack/mission-control/tools/hps-readiness.py --self-test
```

Exit `0` ready · `1` at least one FAIL · `2` the checker errored. Read-only: it opens stores `mode=ro` and
writes nothing. `--self-test` is wired into `verify.sh`, so the rules are proven on every PR; the live run is
an operator step, never CI (CI has no Hermes home).

Use it three ways: at onboarding (a new project is not "stewarded" until the run is clean), at cycle close
(the verdict should change rows), and on a schedule (drift is the default, not the exception).

## 3. What a new install must ship

The rules imply an enrolment packet for every new project — this is the part a template can do for you:

1. **mission** — one paragraph naming the outcome, written by the owner.
2. **1–2 objectives** with `--evaluator command`, a script that is **credential-free** (repo reads via
   `git show <ref>:<path>`, public endpoints via https), and a verifier that exits non-zero *and prints a
   measured number* when it misses. Never one that needs `gh` unless the evaluator's own environment is
   proven to hold the credential.
3. **autonomy policy** — a level, plus, at level ≥3, `command_allowlist` (`python3, git, grep, cat, ls,
   echo, true` is the fleet standard) and both acknowledgements. Without the allowlist every command
   evaluator is refused and the objective reads as a miss.
4. **lead profile** — recorded lead == the profile that holds the plugin and the `project-stewardship`
   toolset. If a different profile is the natural lead, transfer the role; membership is not authority.
5. **registered bots** — one `dockyard_bots` row per active member with declared capabilities.
6. **first cycle, read back** — run one cycle, then confirm `project_objective_evaluations` gained rows. A
   green summary with no rows is rule `evaluations-persisted` failing.

Deliberately **not** required: groups and A2A handoffs. They are optional; leave them empty on purpose
rather than shipping a control that resolves to nothing.

## 4. Reviews and findings live here, not in a home directory

A dated measurement written to `~/.hermes/reviews/*.md` is an orphan: it is not versioned, nothing links to
it, its todos are prose, and the next session re-derives the same findings. So:

- **A measurement** lands in `stack/mission-control/reviews/<date>-<subject>.md` in this repo, as evidence.
- **Its findings** land as **issues** — one per outcome, with an owner, an acceptance line and the rule id
  that will prove it. The review issue links them; it is not itself a work item.
- **Its decisions** land as a picker to the owner, and the answer is recorded on the issue, not on the file.
- **Its rules** — the reusable part — land here, in this file and in the checker, so the next review does not
  have to rediscover them.

The first review under this convention: [`reviews/2026-11-30-hps-alignsynch.md`](reviews/2026-11-30-hps-alignsynch.md),
issues [#56](https://github.com/riolabs-ai/rio.stack/issues/56).

## 5. Accepted exceptions — written down, never silent

An exception is a rule that is broken on purpose, with the reason in this file and the pair in
`ACCEPTED_DUPLICATES` in the checker. It is not a suppressed warning: the code names the exact
project and store, and it stops matching the moment either side changes.

| project | store | why accepted | recorded |
|---|---|---|---|
| `alignsynch` | `profiles/alignsynch/plugin-data/hermes-dockyard/dockyard.db` | the row left behind by the 2026-11-25 HPS consolidation — `enabled=0`, `archived_at` set, nothing reads it. The live row is in `profiles/rio-hps`. | 2026-12-01 (#53) |

Archived, not accepted, and therefore **absent** from the scan: the root store
`~/.hermes/plugin-data/hermes-dockyard/dockyard.db` (one project, `p_96d199da`, migrated to the live
store on 2026-11-30) moved to `profiles/rio-hps/backups/root-store-20261201T003306Z-*` with a manifest
beside it. Also recorded there: `rio-stack` (archived 2026-11-28 in favour of `p_8b3dc3de`) and the
departed `rio` membership row on `p_02a143cd` (removed 2026-12-01, `membership_revisions` bumped to 4,
audit row `membership.removed`).
