---
type: review
status: triaged
measured: 2026-12-02T11:00-03:00
subject: fleet triage — sessions, projects, profiles, boards, worktrees, scratch, docs
rules: HPS-READINESS.md
issues: "#61 (this ledger) · #56 (predecessor, closed) · #55 (readiness gate) · #60 (session hand-off)"
cards: "t_36fb211e (this repo's checkout, .worktrees/, branch prune) · t_0552be40 (session hand-off)"
---

# Triage of this review

Kept as **evidence**, not as a queue. The standing rules extracted from it live in
[`../HPS-READINESS.md`](../HPS-READINESS.md); the work it produced lives in issues and cards.

| this review measured | durable home |
|---|---|
| HPS gate green (0 FAIL · 0 WARN) | issue #61, §1 |
| 25 GB inventory, 10 duplicate classes | issue #61, §2–§3 |
| 736 MB reclaimed, two kill-list items withdrawn | issue #61, §4 |
| 8 open items with owners | issue #61, §5 — each closed or dropped by a card |
| this repo's checkout off `main`, 5 untracked `.worktrees/` | card `t_36fb211e` |

Everything below is the verbatim ledger from issue #61, opened as a review under
`HPS-READINESS.md` §4.

---

# Fleet triage ledger 2026-12-02 — 25 GB measured, 10 duplicates, 736 MB reclaimed, HPS gate green

**Rule set:** `HPS-READINESS.md` (PR #55). **Predecessor:** #56.
**Measured:** 2026-12-02 on prodesk, from `du`, `hermes profile/project/kanban`, `state.db`, `projects.db`, each board's `kanban.db`, `git worktree/branch`, and `hps-readiness.py` from `origin/main`.

This is the triage ledger for the whole surface — sessions, projects, profiles, boards, worktrees, scratch, docs — not a work item. Owner decisions taken in-session:

- **D-A:** execute the mechanical kill-list, file this ledger, close #56.
- **D-B:** the `infra` board owns Hermes/CHO ops; `riostack` becomes product-only.

## 1. HPS gate is green

`python3 stack/mission-control/tools/hps-readiness.py` → **0 FAIL · 0 WARN** (was 8 FAIL · 2 WARN on 11-30). 6 projects enabled: 20+14+8+8+8+8 evaluation rows; every lead/objective/evaluator/membership/mission check `ok`. That is #56's stated done-condition, including HPS-READINESS §3 item 6 (first cycle, read back — mechanised by `evaluations-persisted`).

## 2. Measured inventory

| Surface | Number | Note |
|---|---|---|
| `~/.hermes` | 25 G | hermes-agent 4.5 G · profiles 5.5 G · backups 3.4 G · installs 2.5 G · tools 2.2 G · cache 2.2 G · state.db 1.2 G · boards 1.1 G |
| `~/local/alignsynch` | 16 G | repo 2.7 G + `.worktrees` **12 G** (45 registered, 54 dirs) |
| Profiles | 13 + 1 orphan | `beaconprobe` is 32 K and absent from `profile list` |
| Sessions | 2,645 in 4 stores | root 726 · alignsynch 984 · alignsynch-ops 701 · rio-hps 165 |
| Boards | 7 → 5 | `riolabs` and `asynch-marcom` archived today (both empty) |
| Open cards | 25 | 23 parked: 5×17 d, 1×9 d, 15×8 d, 2×3 d |
| Project registries | 3 | desktop `projects.db` 4 · per-profile CLI 11 · `registry.yaml` 18 |
| Dockyard projects | 8 rows, 6 enabled | vs 18 in the registry → 12 projects have no stewardship record |
| rio.stack checkout | HEAD `feat/rio-cli-v1` | 49 branches, 5 untracked `.worktrees/` inside the repo |

## 3. Duplication register

| # | Duplicate | Evidence |
|---|---|---|
| D1 | two worker profiles for one client | `alignsynch` 984 sessions + `alignsynch-ops` 701, both register project `alignsynch`, 1.7 G |
| D2 | three names for the CHO | `default` profile, dir `hermes-cho`, `TODO.md:562` says `cho` |
| D3 | six provider cards on two boards | archived on `hermes`, blocked on `riostack` |
| D4 | two empty boards | archived today |
| D5 | three project registries | desktop store still points `alignsynch` at the retired `~/Desktop/dev.local` path |
| D6 | two dockyard stores | accepted by HPS §5; stop adding to it |
| D7/D8 | duplicate `tools/` builds, 4 toolchain installs | 2× chromium, 2× cua-driver, 4× `installs/` |
| D9 | dup backups | 330 M under `backups/*-dups` |
| D10 | worktrees with no open card | `~/.hermes/worktrees` 6 dirs; 45 client worktrees for 10 open client cards |

## 4. Executed today (measured, reversible where it matters)

| Action | Reclaimed |
|---|---|
| `infra` board workspace of **done** card `t_79a1dd36` (gateapp node_modules/.next) | 631 M |
| build artifacts (`.venv`, `node_modules`, `__pycache__`, `.pytest_cache`, `.coverage`) inside `~/.hermes/worktrees`, source preserved | 101 M |
| `rio.stack/.eval-code` (untracked third-party copy) → `profiles/rio-hps/backups/triage-20261202/rio.stack-eval-code.tar.gz` (644 K) | 3.9 M |
| boards `riolabs`, `asynch-marcom` archived (recoverable: `kanban/boards/_archived/…`) | — |

**Total: ~736 M reclaimed, no card, issue or commit touched.**

Two items from the kill-list were **withdrawn after inspection** — they are not garbage:

- `~/.hermes/t16-checkout-2KAH` (856 M) is a hermes-agent clone **3 commits ahead of `origin/main`**, carrying 412 lines of unpushed `pm/` fixes with tests. Deleting it would have destroyed a local core patch. Carded for the CHO.
- `~/.hermes/worktrees/{hps-registry-id-guard,no-measure-is-unknown}` are dockyard-plugin source with recent tests. Only their build artifacts were removed.

## 5. Open after this ledger

| Item | Owner | Home |
|---|---|---|
| two profiles for one client; CHO name; orphan `beaconprobe`; retired `rio` assignee | CHO | infra |
| 3 unpushed `pm/` core commits to land or discard | CHO | infra |
| `installs/` 2.5 G, duplicate `tools/`, no backup retention rule | CHO | infra |
| session retention (>30 d, 463 of 726 root sessions) + the 17 d VACUUM window (`t_6801c01c`) | CHO | infra |
| provider programme stays on `riostack` until a cross-board move exists (recreating loses 4–8 comments per card) — **new** Hermes/CHO cards go to `infra` from now on | rio-hps | decision |
| AlignSynch worktree/branch hygiene: 45 worktrees, 80 unmerged branches, 16 `node_modules` | alignsynch | alignsynch |
| `rio.stack` checkout on `feat/rio-cli-v1`, 49 branches, `.worktrees/` inside the repo keeps health `dirty` on every cycle | rio-hps | riostack |

## 6. What "done" means for this ledger

Every row of §5 is closed or explicitly dropped with a reason; `hps-readiness.py` still exits 0; and the next review is filed as `stack/mission-control/reviews/<date>-<topic>.md` with its findings as issues — no measurement lives only in a home directory.
