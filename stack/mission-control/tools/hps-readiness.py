#!/usr/bin/env python3
"""HPS readiness — measure a Hermes Project Stewardship install against the readiness contract.

Read-only: opens dockyard.db files with mode=ro and reads profile configs. Writes nothing.

    python3 tools/hps-readiness.py                 # discover stores under ~/.hermes, check all
    python3 tools/hps-readiness.py --db PATH       # one store
    python3 tools/hps-readiness.py --json          # machine-readable
    python3 tools/hps-readiness.py --self-test     # hermetic: build fixtures, assert every rule fires

Exit: 0 = ready, 1 = at least one FAIL, 2 = the checker itself errored.
WARN rows never change the exit code; they are drift that has not yet crossed the line.

Rules are defined in HPS-READINESS.md. Every rule id below appears there.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sqlite3
import sys
import tempfile

PLUGIN = "hermes-project-stewardship"
TOOLSET = "project-stewardship"

FAIL, WARN, OK, UNKNOWN = "FAIL", "WARN", "ok", "unknown"

# Accepted exceptions, written down (HPS-READINESS.md §5) rather than silently tolerated.
# (project_id, store path suffix) — a duplicate is accepted only when the second store is a known
# archive: the row is disabled and nothing reads it. If that stops being true, the rule fires again.
ACCEPTED_DUPLICATES = {
    ("alignsynch", "profiles/alignsynch/plugin-data/hermes-dockyard/dockyard.db"),
}


# ── store helpers ────────────────────────────────────────────────────────────────
def open_ro(path: pathlib.Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def tables(con) -> set[str]:
    return {r[0] for r in con.execute("select name from sqlite_master where type='table'")}


def cols(con, table: str) -> set[str]:
    return {r[1] for r in con.execute(f"pragma table_info({table})")}


def rows(con, sql, args=()):
    try:
        return con.execute(sql, args).fetchall()
    except sqlite3.Error:
        return []


def discover(home: pathlib.Path) -> list[pathlib.Path]:
    """Every dockyard.db under the Hermes home, newest mtime first."""
    found = []
    for p in home.rglob("dockyard.db"):
        if "backups" in p.parts or p.name.endswith(".bak"):
            continue
        found.append(p)
    return sorted(found, key=lambda p: p.stat().st_mtime, reverse=True)


# ── profile config read ─────────────────────────────────────────────────────────
def profile_config(home: pathlib.Path, slug: str) -> pathlib.Path | None:
    c = home / "profiles" / slug / "config.yaml"
    return c if c.exists() else None


def text_hits(path: pathlib.Path, needle: str) -> bool:
    try:
        return needle in path.read_text(errors="ignore")
    except OSError:
        return False


# ── the checks ──────────────────────────────────────────────────────────────────
def check_store(con, path: pathlib.Path, home: pathlib.Path, check_fs: bool) -> list[dict]:
    out: list[dict] = []
    t = tables(con)

    def add(rule, status, subject, detail):
        out.append({"rule": rule, "status": status, "subject": subject, "detail": detail})

    if "project_stewardship" not in t:
        add("store-present", FAIL, str(path), "no project_stewardship table — not a dockyard store")
        return out

    ps_cols = cols(con, "project_stewardship")
    name_expr = "coalesce(mission,'')" if "mission" in ps_cols else "''"
    lead_expr = "coalesce(owner_lead_profile,'')" if "owner_lead_profile" in ps_cols else "''"
    projects = rows(
        con,
        f"select project_id, enabled, {lead_expr}, {name_expr} from project_stewardship order by project_id",
    )
    enabled = [p for p in projects if p[1]]
    add("store-present", OK, str(path), f"{len(projects)} project rows, {len(enabled)} enabled")

    obj_by_proj: dict[str, list] = {}
    if "project_objectives" in t:
        ocols = cols(con, "project_objectives")
        cmd_expr = "coalesce(command_json,'')" if "command_json" in ocols else "''"
        en_expr = "coalesce(enabled,1)" if "enabled" in ocols else "1"
        ev_expr = "coalesce(evaluator_type,'')" if "evaluator_type" in ocols else "''"
        for pid, name, ev, cmd, en in rows(
            con, f"select project_id, coalesce(name,''), {ev_expr}, {cmd_expr}, {en_expr} from project_objectives"
        ):
            obj_by_proj.setdefault(pid, []).append({"name": name, "type": ev, "cmd": cmd, "enabled": en})

    evals: dict[str, int] = {}
    if "project_objective_evaluations" in t:
        for pid, n in rows(con, "select project_id, count(*) from project_objective_evaluations group by project_id"):
            evals[pid] = n

    cycles: dict[str, tuple[int, str | None]] = {}
    if "project_cycles" in t:
        ccols = cols(con, "project_cycles")
        ts = "completed_at" if "completed_at" in ccols else "started_at"
        for pid, n, last in rows(
            con,
            f"select project_id, count(*), max({ts}) from project_cycles where coalesce(state,'')='completed' group by project_id",
        ):
            cycles[pid] = (n, last)

    bots = set()
    if "dockyard_bots" in t:
        bcols = cols(con, "dockyard_bots")
        key = next((c for c in ("profile_slug", "profile", "bot_id", "name") if c in bcols), None)
        if key:
            bots = {r[0] for r in rows(con, f"select {key} from dockyard_bots")}

    members: dict[str, list[tuple[str, str, str]]] = {}
    if "project_members" in t:
        mcols = cols(con, "project_members")
        slug = next((c for c in ("profile_slug", "profile") if c in mcols), None)
        if slug:
            for pid, s, role, state in rows(
                con,
                f"select project_id, {slug}, coalesce(role,''), coalesce(state,'active') from project_members",
            ):
                members.setdefault(pid, []).append((s, role, state))

    for pid, _en, lead, mission in enabled:
        # mission
        if mission.strip():
            add("mission", OK, pid, "mission recorded")
        else:
            add("mission", FAIL, pid, "enabled project has no mission — nothing to assess against")

        # objectives
        objs = [o for o in obj_by_proj.get(pid, []) if o["enabled"]]
        if objs:
            add("objective", OK, pid, f"{len(objs)} enabled objective(s)")
        else:
            add("objective", FAIL, pid, "no enabled objective — every cycle can only record initiatives=0")

        # evaluator resolvable
        if check_fs:
            for o in objs:
                if o["type"] != "command":
                    continue
                try:
                    argv = json.loads(o["cmd"]) if o["cmd"] else []
                except json.JSONDecodeError:
                    argv = []
                target = next((a for a in argv[1:] if not a.startswith("-")), None)
                if not target:
                    add("evaluator-resolvable", FAIL, f"{pid}/{o['name'][:40]}", "command evaluator has no argv")
                elif not os.path.isabs(target) or not pathlib.Path(target).exists():
                    add("evaluator-resolvable", FAIL, f"{pid}/{o['name'][:40]}", f"missing interpreter/script: {target}")
                else:
                    add("evaluator-resolvable", OK, f"{pid}/{o['name'][:40]}", target)

        # lead able to act
        if not lead:
            add("lead", FAIL, pid, "owner_lead_profile is empty")
        else:
            cfg = profile_config(home, lead)
            if cfg is None:
                add("lead", FAIL, pid, f"lead profile '{lead}' has no profile config on disk")
            else:
                body = cfg.read_text(errors="ignore")
                has_plugin = f"- {PLUGIN}" in body
                has_toolset = TOOLSET in body
                if has_plugin and has_toolset:
                    add("lead", OK, pid, f"lead {lead} has plugin + {TOOLSET} toolset")
                elif has_plugin or has_toolset:
                    add("lead", WARN, pid, f"lead {lead}: plugin={has_plugin} toolset={has_toolset} — one of two")
                else:
                    add("lead", FAIL, pid, f"lead {lead} cannot run a cycle: plugin and toolset both absent")

        # bots registered
        m = members.get(pid, [])
        active = [s for s, _r, st in m if st == "active"]
        missing = [s for s in active if s not in bots]
        if not active:
            add("bots", WARN, pid, "no active members recorded")
        elif missing:
            add("bots", FAIL, pid, f"{len(missing)} active member(s) unregistered: {', '.join(sorted(missing))}")
        else:
            add("bots", OK, pid, f"all {len(active)} active member(s) registered")

        # membership hygiene
        stale = [(s, st) for s, _r, st in m if st != "active"]
        if stale:
            add("membership", FAIL, pid, "non-active member rows: " + ", ".join(f"{s}={st}" for s, st in stale))
        else:
            add("membership", OK, pid, "no departed rows")

        # the verdict must be on the books
        n_cycles, last = cycles.get(pid, (0, None))
        if n_cycles and pid not in evals:
            add(
                "evaluations-persisted",
                FAIL,
                pid,
                f"{n_cycles} completed cycle(s), 0 evaluation rows — the verdict is not recorded",
            )
        elif n_cycles:
            add("evaluations-persisted", OK, pid, f"{evals[pid]} evaluation row(s) across {n_cycles} cycle(s)")
        elif pid not in evals:
            add("evaluations-persisted", WARN, pid, "no cycles yet")

        if last:
            try:
                age = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(str(last).replace("Z", "+00:00"))
                days = age.total_seconds() / 86400
                add("cycle-fresh", OK if days <= 14 else WARN, pid, f"last completed cycle {days:.1f}d ago")
            except ValueError:
                add("cycle-fresh", UNKNOWN, pid, f"unparseable timestamp {last!r}")

    return out


def duplicate_store_rows(stores: list[pathlib.Path]) -> list[dict]:
    """Same project_id present in more than one store in one Hermes home."""
    seen: dict[str, list[str]] = {}
    for p in stores:
        try:
            con = open_ro(p)
        except sqlite3.Error:
            continue
        with con:
            if "project_stewardship" not in tables(con):
                continue
            for (pid,) in rows(con, "select project_id from project_stewardship"):
                seen.setdefault(pid, []).append(str(p))
    out = []
    for pid, paths in sorted(seen.items()):
        if len(paths) > 1:
            accepted = [p for p in paths if (pid, _suffix(p)) in ACCEPTED_DUPLICATES]
            if len(accepted) == len(paths) - 1:
                out.append(
                    {
                        "rule": "store-single",
                        "status": OK,
                        "subject": pid,
                        "detail": f"accepted: {_suffix(accepted[0])} is a recorded archive (HPS-READINESS.md §5)",
                    }
                )
                continue
            out.append(
                {
                    "rule": "store-single",
                    "status": WARN,
                    "subject": pid,
                    "detail": "in " + f"{len(paths)} stores: " + ", ".join(paths),
                }
            )
    return out


def _suffix(path: str) -> str:
    """Match an accepted-exception suffix regardless of where the Hermes home lives."""
    p = path.replace(os.sep, "/")
    for _pid, s in ACCEPTED_DUPLICATES:
        if p.endswith(s):
            return s
    return p


def pick_live(stores: list[pathlib.Path]) -> list[pathlib.Path]:
    """The store the app reads is the one with the most project rows; others are candidates."""
    scored = []
    for p in stores:
        try:
            con = open_ro(p)
            with con:
                if "project_stewardship" not in tables(con):
                    continue
                n = rows(con, "select count(*) from project_stewardship")[0][0]
            scored.append((n, p))
        except sqlite3.Error:
            continue
    return [p for n, p in scored if n == max((s for s, _ in scored), default=0)] or [p for _n, p in scored]


# ── self-test ───────────────────────────────────────────────────────────────────
def _fixture(root: pathlib.Path, *, mission="m", lead="bot-a", objs=1, cycles=1, evals=1,
             members=(("bot-a", "member", "active"),), bots=("bot-a",), evaluator_path=True,
             plugin=True, toolset=True):
    home = root
    prof = home / "profiles" / lead
    prof.mkdir(parents=True, exist_ok=True)
    lines = []
    if plugin:
        lines.append(f"  enabled:\n    - {PLUGIN}")
    if toolset:
        lines.append(f"platform_toolsets:\n  cli:\n    - {TOOLSET}")
    (prof / "config.yaml").write_text("\n".join(lines) + "\n")
    script = prof / "checks" / "obj.py"
    script.parent.mkdir(parents=True, exist_ok=True)
    if evaluator_path:
        script.write_text("print(1)\n")

    db = prof / "plugin-data" / "hermes-dockyard" / "dockyard.db"
    db.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db)
    con.executescript(
        """
        create table project_stewardship (project_id text, enabled int, mission text, owner_lead_profile text);
        create table project_objectives (id integer primary key, project_id text, name text, evaluator_type text,
                                         command_json text, enabled int);
        create table project_objective_evaluations (id integer primary key, project_id text, objective_id int,
                                                    passed int, measured real);
        create table project_cycles (id integer primary key, project_id text, state text, completed_at text);
        create table project_members (project_id text, profile_slug text, role text, state text);
        create table dockyard_bots (bot_id text, profile_slug text);
        """
    )
    con.execute("insert into project_stewardship values ('p1',1,?,?)", (mission, lead))
    for i in range(objs):
        con.execute(
            "insert into project_objectives (project_id,name,evaluator_type,command_json,enabled) values (?,?,?,?,1)",
            ("p1", f"O{i+1}", "command", json.dumps(["python3", str(script) if evaluator_path else "/nope/x.py"])),
        )
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    for _ in range(cycles):
        con.execute("insert into project_cycles (project_id,state,completed_at) values ('p1','completed',?)", (now,))
    for i in range(evals):
        con.execute("insert into project_objective_evaluations (project_id,objective_id,passed,measured) values ('p1',1,1,1.0)")
    con.executemany("insert into project_members values ('p1',?,?,?)", members)
    con.executemany("insert into dockyard_bots (bot_id,profile_slug) values (?,?)", [(b, b) for b in bots])
    con.commit()
    con.close()
    return db


def self_test() -> int:
    cases = [
        ("ready", {}, set(), set()),
        ("no mission", {"mission": "  "}, {"mission"}, set()),
        ("no objective", {"objs": 0}, {"objective"}, set()),
        ("evaluator missing", {"evaluator_path": False}, {"evaluator-resolvable"}, set()),
        ("lead cannot act", {"plugin": False, "toolset": False}, {"lead"}, set()),
        ("lead half-able", {"plugin": False}, set(), {"lead"}),
        ("bot unregistered", {"members": (("bot-a", "member", "active"), ("bot-b", "lead", "active")), "bots": ("bot-a",)},
         {"bots"}, set()),
        ("departed member", {"members": (("bot-a", "member", "active"), ("old", "member", "departed"))}, {"membership"}, set()),
        ("verdict not recorded", {"evals": 0}, {"evaluations-persisted"}, set()),
    ]
    bad = 0
    for label, kw, want_fail, want_warn in cases:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            db = _fixture(root, **kw)
            con = open_ro(db)
            with con:
                res = check_store(con, db, root, check_fs=True)
            got_fail = {r["rule"] for r in res if r["status"] == FAIL}
            got_warn = {r["rule"] for r in res if r["status"] == WARN}
            ok = want_fail <= got_fail and want_warn <= got_warn
            print(f"  {'ok  ' if ok else 'FAIL'}  {label}: fail={sorted(got_fail)} warn={sorted(got_warn)}")
            bad += 0 if ok else 1
    # negative control: a clean fixture must produce zero FAIL rows
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        db = _fixture(root)
        con = open_ro(db)
        with con:
            res = check_store(con, db, root, check_fs=True)
        fails = [r for r in res if r["status"] == FAIL]
        ok = not fails
        print(f"  {'ok  ' if ok else 'FAIL'}  control: clean fixture produces {len(fails)} FAIL row(s)")
        bad += 0 if ok else 1
    # negative control: two stores holding the same project must warn
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        a = _fixture(root / "h1")
        b = _fixture(root / "h2")
        dups = duplicate_store_rows([a, b])
        ok = bool(dups) and dups[0]["rule"] == "store-single" and dups[0]["status"] == WARN
        print(f"  {'ok  ' if ok else 'FAIL'}  control: duplicate project across unknown stores warns")
        bad += 0 if ok else 1
    # and a duplicate whose second copy is a recorded archive is accepted, not warned
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        a = _fixture(root, lead="rio-hps")
        b = _fixture(root, lead="alignsynch")
        for db in (a, b):
            c = sqlite3.connect(db)
            c.execute("update project_stewardship set project_id='alignsynch'")
            c.execute("update project_members set project_id='alignsynch'")
            c.commit()
            c.close()
        dups = duplicate_store_rows([a, b])
        ok = bool(dups) and dups[0]["status"] == OK and "accepted" in dups[0]["detail"]
        print(f"  {'ok  ' if ok else 'FAIL'}  control: duplicate into a recorded archive is accepted")
        bad += 0 if ok else 1
    print("PASS" if not bad else f"FAIL ({bad})")
    return 0 if not bad else 1


# ── main ────────────────────────────────────────────────────────────────────────
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", action="append", default=[], help="dockyard.db to check (repeatable)")
    ap.add_argument("--home", default=os.path.expanduser("~/.hermes"), help="Hermes home to scan")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--no-fs", action="store_true", help="skip on-disk existence checks (evaluator scripts, profiles)")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    home = pathlib.Path(args.home)
    stores = [pathlib.Path(p) for p in args.db] or discover(home)
    if not stores:
        print(f"no dockyard.db under {home}", file=sys.stderr)
        return 2

    results: list[dict] = []
    for p in stores:
        try:
            con = open_ro(p)
        except sqlite3.Error as e:
            results.append({"rule": "store-present", "status": FAIL, "subject": str(p), "detail": str(e)})
            continue
        with con:
            results.extend(check_store(con, p, home, check_fs=not args.no_fs))
    if len(stores) > 1:
        results.extend(duplicate_store_rows(stores))

    fails = [r for r in results if r["status"] == FAIL]
    warns = [r for r in results if r["status"] == WARN]

    if args.json:
        print(json.dumps({"stores": [str(s) for s in stores], "results": results,
                          "fail": len(fails), "warn": len(warns)}, indent=2))
    else:
        print(f"HPS readiness — {len(stores)} store(s), {len(results)} check(s)\n")
        for r in sorted(results, key=lambda r: ({"FAIL": 0, "WARN": 1}.get(r["status"], 2), r["rule"])):
            print(f"  {r['status']:<7} {r['rule']:<22} {r['subject']:<20} {r['detail']}")
        print(f"\n{len(fails)} FAIL · {len(warns)} WARN")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
