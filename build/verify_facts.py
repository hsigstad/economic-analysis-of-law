#!/usr/bin/env python3
"""
verify_facts — static (offline) consistency checks for the year-varying course
facts in docs/course.json. This is the first step of the /course-facts skill and
is safe to run in CI. It does NOT touch the network; the live checks (calendar,
official exam schedule, live Canvas) are done by the skill using session tools.

    python build/verify_facts.py        # exit 0 = all consistent, 1 = problems

Checks:
  1. logistics schema present and dates parse.
  2. Generated docs/canvas/*.html match a fresh render (nothing stale / hand-edited).
  3. Templates + syllabus source use the {{tokens}} — no hard-coded year-varying
     facts that could drift (exam datetime, room, meeting time).
  4. Generated Canvas pages have no leftover {{tokens}}.
  5. Internal sanity: exam is after the last session; meeting start < end.
"""
import datetime as _dt
import pathlib
import sys

import build_canvas as bc

ROOT = pathlib.Path(__file__).resolve().parent.parent
SYLLABUS = ROOT / "syllabus" / "syllabus.org"
problems = []
notes = []


def check(cond, msg):
    (notes if cond else problems).append(("ok" if cond else "FAIL", msg))


def main():
    course = bc.load_course()
    log = course.get("logistics") or {}

    # 1. schema
    check("meeting" in log and "term" in log and "exam" in log,
          "logistics has meeting / term / exam")
    m, t, e = log.get("meeting", {}), log.get("term", {}), log.get("exam", {})
    for k in ("weekday", "start", "end", "room"):
        check(k in m, f"logistics.meeting.{k} present")
    try:
        first = _dt.date.fromisoformat(t["first_session"])
        last = _dt.date.fromisoformat(t["last_session"])
        exam = _dt.date.fromisoformat(e["date"])
        check(True, f"term dates parse ({first} → {last})")
        # 5. sanity
        check(last <= exam, f"exam ({exam}) is after the last session ({last})")
        check(m["start"] < m["end"], f"meeting start < end ({m['start']}–{m['end']})")
        check(e["start"] < e["end"], f"exam start < end ({e['start']}–{e['end']})")
        notes.append(("info", f"derived exam: {bc.exam_when(course)}"))
        notes.append(("info", f"derived meeting: {bc.meeting_str(course)} ({bc.term_str(course)})"))
    except (KeyError, ValueError) as ex:
        problems.append(("FAIL", f"logistics dates do not parse: {ex}"))
        exam = None

    # 2. generated Canvas pages match a fresh render
    fresh = bc.render_all(course)
    for name, expected in fresh.items():
        on_disk = (bc.CANVAS / name)
        actual = on_disk.read_text(encoding="utf-8") if on_disk.exists() else None
        check(actual == expected,
              f"docs/canvas/{name} is up to date"
              + ("" if actual == expected else " — run: python build/build_canvas.py"))
        # 4. no leftover tokens
        check("{{" not in expected, f"docs/canvas/{name} has no leftover tokens")

    # 3. no hard-coded year-varying facts in templates or the syllabus source
    literals = []
    if exam:
        literals = [
            (bc.exam_when(course).replace("&ndash;", "–"), "exam datetime → use {{EXAM_WHEN}}"),
            (f"{exam.day} {exam:%B %Y}", "exam long date → use {{EXAM_WHEN}}"),
        ]
    literals += [
        (m.get("room", "\0"), "meeting room → use {{MEETING}}"),
        (f"{m.get('start')}–{m.get('end')}", "meeting time → use {{MEETING}}"),
    ]
    sources = list((bc.TPL).glob("*.html")) + [SYLLABUS]
    for src in sources:
        text = src.read_text(encoding="utf-8")
        rel = src.relative_to(ROOT)
        for lit, why in literals:
            if lit and lit in text:
                problems.append(("FAIL", f"{rel} hard-codes '{lit}' ({why})"))

    # report
    print("course-facts · static verification\n")
    for tag, msg in notes:
        print(f"  [{tag}] {msg}")
    for tag, msg in problems:
        print(f"  [{tag}] {msg}")
    print()
    if problems:
        print(f"✗ {len(problems)} problem(s). Fix course.json / regenerate, then re-run.")
        return 1
    print("✓ all static checks passed. Next: run the live checks (calendar / exam schedule / Canvas).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
