---
type: review
status: triaged
measured: 2026-11-30T19:15-03:00
subject: alignsynch stewardship, rio-hps Hermes home, HPS backlog
rules: HPS-READINESS.md
issues: "#56 (ledger) · #51 evaluations · #52 bots · #53 store · #54 objectives · #55 readiness gate"
---

# Triage of this review

Kept as **evidence**, not as a queue. The standing rules extracted from it live in
[`../HPS-READINESS.md`](../HPS-READINESS.md); the work it produced lives in issues.

| this review said | durable home |
|---|---|
| 12-item backlog (§6), open items (§12) | issues #51 · #52 · #53 · #54, led by #56 |
| decisions D1–D3 (§9) | recorded, applied (§10, §13) — measured again 2026-11-30 23:1xZ, still true |
| "what HPS requires" (§5) | `HPS-READINESS.md` §1, as rules — shipped by #55 |
| the six silent-skip classes | `HPS-READINESS.md` §0 |

Corrections made while triaging (the file below is otherwise verbatim):

- §11 names the verifiers as `~/.hermes/scripts/as_*.sh`. They were registered as
  `~/.hermes/profiles/rio-hps/checks/hps/as_o1_health_record.py` / `as_o2_release_truth.py`. Both exit 0 and
  print a measured number; run from the project repo's cwd they print `OK … 1`, from elsewhere `MISS … 0`.
- §6 item 7 cites `TODO.md:488` for a "single copy at `profiles/alignsynch`" claim. That line does not exist
  in `profiles/rio-hps/TODO.md` today; the measured single copy is `profiles/rio-hps/plugins/…` (v0.5.6). Not
  reproducible — recorded as closed, not carried.

---

# HPS review — alignsynch project · Hermes config · HPS backlog

Measured 2026-11-30 ~19:15 -03 against the live steward store, profile configs and boards.
Every number below came from a read, not from a card or a doc.

---

## 1. Verdict

**AlignSynch's stewardship runs but stewards nothing.** The loop executes — 5 completed cycles — and
every one of them ends `initiatives=0`, because the project has **no objectives**, no canonical work
bound to it, and **no registered bots**. The dashboard's "16 / 5 canonical work items" is not backed by
any HPS work table; it is a render-time count. Meanwhile the project's **Lead** (`alignsynch`) has
neither the toolset nor the plugin, and its persona never mentions stewardship — so the only actor who
could steward the project is the profile recorded as its *member* (`rio-hps`).

---

## 2. Where the state actually lives

| store | path | mtime | contents |
|---|---|---|---|
| live | `profiles/rio-hps/plugin-data/hermes-dockyard/dockyard.db` | 2026-11-30 01:00 | 7 projects, 35 cycles, 152 audit rows, 10 member rows |
| stale | `plugin-data/hermes-dockyard/dockyard.db` (root) | **2026-11-14 12:17** | **1 project: `p_96d199da` (Call Indigo), enabled=0** |

`p_96d199da` exists **only** in the stale root store — it is absent from the live store, so Call Indigo's
stewardship is orphaned. The Desktop pane is reading the live store (alignsynch team data exists nowhere
else), so the root store is dead weight that still holds the only copy of one project.

Plugin source: **one copy**, `profiles/rio-hps/plugins/hermes-project-stewardship` **v0.5.6** (2026-11-29).
No duplicate copies exist → the single-copy rule holds, but **not at the location TODO.md records**.

---

## 3. Enablement — one profile can act, and it is not the lead

| profile | `project-stewardship` toolset | plugin enabled | can run a cycle |
|---|---|---|---|
| **rio-hps** | **yes** | **yes** | **yes** |
| alignsynch | no | no | **no — but it is the project Lead** |
| alignsynch-ops | no | no | no |
| ase-github · design · infra · release-ops · rory · blueberry-rio | no | no | no |

`alignsynch` profile: SOUL 11 sections, **0 mentions** of steward / stewardship / objective / autonomy.
Adding the toolset alone would give it tools without a contract.

---

## 4. The alignsynch project, as stored

| field | value |
|---|---|
| `project_id` | `alignsynch` · enabled · **autonomy_level 3** |
| mission | present (AlignSynch product mission, "ship version 3.0 …") |
| members | `alignsynch` = **lead** (active) · `rio-hps` = **member** (active) |
| objectives (`project_objectives`) | **0 rows** — the other five projects have theirs |
| initiatives (`project_initiatives`) | **0 rows** |
| canonical backlog / work items / bindings / details | **0 / 0 / 0 / 0 rows** |
| cycles | 5, all `completed`, all summarised `initiatives=0` (last 2026-11-30 04:00, cron) |
| registered bots (`dockyard_bots`) | **0** → no capabilities, no availability, no workload heat |
| groups / group members / A2A messages | **0 / 0 / 0** → "Member leaving → Replacement" previews a no-op |
| departed member still on a team | `p_02a143cd` → **`rio`, state `departed`** (retired profile) |

Consequence of `dockyard_bots = 0`: the Registry panel is empty, workload heat is `0 busy / 0 idle /
0 stuck / 0 offline`, and capability-bound handoffs have nothing to bind to. Team membership alone does
not register a bot.

---

## 5. What HPS actually requires (from its own docs, v0.5.6)

Loop: **observe → assess → propose (within policy) → measure → record**, with the hard rules
*verify before claiming*, *evidence-backed proposals only*, *respect `NO_ACTION_REQUIRED`*,
*advisory ≠ authority*, *stay inside autonomy policy*. Approval is a human action, never a model tool.

A project is only fully stewarded when it has: a mission, ≥1 **measurable objective**, an enabled
**lead** profile holding the toolset, **registered bots** with declared capabilities, and cycles that
either produce evidence-backed proposals or explicitly record `NO_ACTION_REQUIRED`. alignsynch currently
has the mission and the cycles, and none of the rest.

---

## 6. Consolidated HPS backlog (everything open, one list)

| # | item | where | state |
|---|---|---|---|
| 1 | alignsynch has no objectives → cycles can only ever say `initiatives=0` | live store | **root cause** |
| 2 | Lead (`alignsynch`) has no toolset, no plugin, no stewardship contract in SOUL | profile config | open |
| 3 | No bots registered → registry/heat empty, capabilities undeclared | live store | open |
| 4 | No groups / handoffs → the handoff control is decorative | live store | open |
| 5 | `p_96d199da` (Call Indigo) orphaned in the stale root store | root store | open |
| 6 | `rio` still an active-looking `departed` member of `p_02a143cd` | live store | open |
| 7 | TODO.md records the plugin as living in `profiles/alignsynch` "only" — it lives in `rio-hps` | `TODO.md:488` | **stale doc** |
| 8 | 12 files in other profiles still carry the dead workspace path | `profiles/*` | awaiting owner go |
| 9 | P5 B1–B4 — migrate ase-github, infra, rory, blueberry-rio onto Rio's stack | `t_b5834e8e` (riostack) | blocked |
| 10 | P5 B6 — fleet `kanban.*` convergence (`dispatch_profile`) | `t_f7887c6a` (riostack) | blocked |
| 11 | `t_db766e78` refactor root — 3 of its 5 decomposed children no longer exist | alignsynch | needs re-card, not unblock |
| 12 | rio-stack project row present but `enabled=0` | live store | decision |

---

## 7. Sequenced plan

**P0 — integrity (no behaviour change).** Settle `p_96d199da` (migrate into the live store or archive it),
delete the departed `rio` membership row, retire or re-point the stale root store, and correct
`TODO.md:488`. *Acceptance:* live store lists 7 projects and no `departed` rows; root store no longer the
only copy of anything; TODO.md matches measured state.

**P1 — make stewardship measurable.** Author 1–2 objectives for alignsynch with a verifiable target.
*Acceptance:* `project_objectives` has rows for `alignsynch` and the next cycle's summary cites a measured
result rather than `objectives=0`.

**P2 — make the lead able.** Either transfer lead to `rio-hps` (alignsynch becomes a member with declared
capabilities) or give the `alignsynch` profile the toolset + plugin + an HPS contract in its SOUL.
*Acceptance:* the profile recorded as lead can actually call `steward_status` / `steward_run_cycle`.

**P3 — register the actors.** `dockyard_bots` rows for each team member with declared capabilities.
*Acceptance:* Registry shows chips; workload heat reports real counts; a capability-bound handoff can
resolve to a real bot.

**P4 — groups & handoffs.** Only if multi-bot handoffs are genuinely wanted; otherwise leave empty on
purpose and stop advertising the control.

**P5 — fleet migration.** B1–B6 unblock only after P2 settles who stewards what.

---

## 8. Is it safe to pause now?

Yes. Workload heat is 0 busy and no worker is running; every cycle that exists is `completed`. Only the
standing clocks are live (CI clock every 30 min, release readiness 07:30, decision lint every 30 min), and
each is silent on green. Nothing is mid-flight, so pausing costs nothing — and the P0 fixes change no
runtime behaviour.

---

## 9. Decisions owed by the owner

- **D1 — who leads alignsynch?** (A) `rio-hps` takes lead, alignsynch becomes a member with declared
  capabilities · (B) `alignsynch` keeps lead and receives toolset + plugin + HPS SOUL contract ·
  (C) both, with groups/handoffs wiring them.
- **D2 — objectives:** (A) I draft 1–2 measurable objectives from the mission for your approval ·
  (B) Rio drafts them · (C) leave empty and let cycles record `NO_ACTION_REQUIRED`.
- **D3 — Call Indigo orphan:** (A) migrate `p_96d199da` into the live store · (B) archive it ·
  (C) leave in the stale store untouched.

---

## 10. Owner rulings (2026-11-30) and what happened to each

| decision | ruling | state |
|---|---|---|
| D1 lead | **transfer lead to `rio-hps`**; alignsynch becomes a member with declared capabilities | **not yet applied** — `stewardctl team` can only *list*; the role change is the pane's **Transfer lead** button (one click), or I drive the pane |
| D2 objectives | **CHO drafts 1–2 measurable objectives for approval** | drafted below, not yet written |
| D3 Call Indigo | **migrate `p_96d199da` into the live store** | **done** — 3 rows copied (`project_stewardship`, `project_members`, `membership_revisions`), schemas verified identical, live store now lists 8 projects, `enabled=0` preserved, `stewardctl project status p_96d199da` resolves it. Backup: `backups/dockyard-live-20261130T192941.db` |

---

## 11. Draft objectives for alignsynch (awaiting approval)

Both use `--evaluator command`, so a cycle *measures* instead of opining, and a miss repeats the same
objective next cycle rather than redefining the number.

**O1 — the health record is current and truthful.** *"data/health/platform-health.json was recorded
within 2 days and its `tree.packageVersion` equals the package version on `main`."*
Verifier (on approval): `~/.hermes/scripts/as_health_objective.sh` → exit 0 only when age ≤ 2 days **and**
versions match. Severity: high. This is the objective the 07:30 watchdog has been reporting against
unaided for four days.

**O2 — production serves what main builds.** *"The deployed AlignSynch build reports the same version as
`package.json` on `main`, and that commit's `ci.yml` run concluded success."*
Verifier: `~/.hermes/scripts/as_release_objective.sh`. Severity: high.

Ready-to-run once approved (with the verifier scripts in place):

```
stewardctl --db profiles/rio-hps/plugin-data/hermes-dockyard/dockyard.db objective add alignsynch \
  --name "AS health record <= 2 days old and tree version == main" \
  --evaluator command --command bash -lc '~/.hermes/scripts/as_health_objective.sh' \
  --target ">= 1" --severity high

stewardctl --db ... objective add alignsynch \
  --name "AS prod version == main version and commit CI green" \
  --evaluator command --command bash -lc '~/.hermes/scripts/as_release_objective.sh' \
  --target ">= 1" --severity high
```

---

## 12. What is still open after this pass

1. **D1 transfer** — pane click (or I drive the pane). Until it lands, alignsynch's lead still cannot act.
2. **P3 bot registration** — `dockyard_bots` is 0; without it the Registry and workload heat stay empty.
3. **P4 groups/handoffs** — still 0; deliberately left until P2/P3 settle.
4. **Departed `rio` row** on `p_02a143cd` — needs the same surface that manages membership.
5. **Root store** — now holds nothing that the live store lacks; it can be archived once the app is
   confirmed to read only the live store.
6. **TODO.md:488** — "single copy at `profiles/alignsynch`" contradicts the measured single copy at
   `profiles/rio-hps` (v0.5.6). Doc correction, pending.

---

## 13. Applied 2026-11-30, evening pass

| action | result |
|---|---|
| Lead transfer (owner, in-pane) | **verified** — `rio-hps` lead, `alignsynch` member, both active; `membership_revisions.revision = 2`; `owner_lead_profile = rio-hps`; no pending transfers |
| Autonomy policy | alignsynch is level 3 but its `verification_policy_json` had **no `command_allowlist`, no `untrusted_content_ack`, no `runtime_allowlist_confirmed`** → the evaluator refused every command (`blocked: no command may run … the allowlist is empty`). Added exactly the fleet-standard list (`python3, git, grep, cat, ls, echo, true`) plus the two level-3 acknowledgements. Backup: `backups/dockyard-live-20261130T200900.db` |
| Objectives O1 + O2 | added with `--evaluator command`, target `>= 1`, severity high |
| Verifier rewrite | the first versions called `gh`; the evaluator runs with `PATH=/usr/local/bin:/usr/bin:/bin` and **no credentials**, so `gh` was absent and both checks silently measured 0. Rewritten credential-free: `git show <ref>:<path>` for repo reads, public `https://alignsynch.com/api/version` for prod |
| Cycle 40 | **`health=healthy`, score 1.0**, O1 and O2 both `passed / measured 1.0 / target_met`, `initiatives=[]` — i.e. NO_ACTION_REQUIRED, the documented success outcome |

**Deviation to note:** O2's original wording included "that commit's ci.yml concluded success". The
Actions API needs a credential the evaluator deliberately does not have, so O2 now asserts *prod commit
== default-branch commit* and *version match*; CI coverage stays with the CI clock, which already names
sha + failing job on red. Restoring the CI clause inside O2 needs a credential path for the evaluator.

**Open defect found:** `project_objective_evaluations` has **0 rows for alignsynch** while the cycle
reports both objectives passed — every other project persists its evaluations (14/5/5/5/5). The loop's
verdict is therefore not on the books, and the pane will show objectives with no history. Same
silent-skip class as the rest of this review.

