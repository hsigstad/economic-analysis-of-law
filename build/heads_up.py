#!/usr/bin/env python3
"""Canvas announcements (draft-and-notify; posts are sign-off-gated).

This course's model differs from the bachelor course's: its problem sets are graded and **handed
in**, but their questions are ALSO the in-class discussion questions — discussed
one at a time (with hints) in the session given by the `discussions` manifest in
course.json, which students should ATTEMPT beforehand. So two message types:

  attempt  — "look at and attempt the question(s) we'll discuss this Thursday
             before class." Reads course.json `discussions` (mirrors the Norwegian course's
             `ovinger` convention: `discuss` = session number). Not a submit nag.
  handin   — a hand-in reminder ~the Monday before a PS deadline.

We do NOT nag students to "solve" a PS, and do NOT post "we'll go over the
solutions" (Henrik 2026-08-30).

Shared Canvas scaffolding: teach/teach/build/canvas_announce.py.

Usage:
    python build/heads_up.py attempt                 # coming Thursday's discussion Q(s)
    python build/heads_up.py attempt --date 2026-08-27
    python build/heads_up.py handin                  # PS deadlines within the window
    python build/heads_up.py handin --date 2026-09-14
    python build/heads_up.py <mode> --post           # post to Canvas (sign-off gate!)
"""
import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "..", "..", "teach", "build"))
from canvas_announce import next_weekday, post_announcement, render_plain  # noqa: E402

COURSE_JSON = os.path.join(HERE, "docs", "course.json")
COURSE_ID = 2876
SITE = "https://hsigstad.github.io/economic-analysis-of-law"
HANDIN_LOOKAHEAD = 4   # remind if a PS deadline falls within this many days of the run (Mon→Wed = 2)


def _load():
    return json.load(open(COURSE_JSON))


def _ps_href(course, code):
    """Best-effort site link for a PS code (from a session's problem_set entry)."""
    for s in course["sessions"]:
        ps = s.get("problem_set")
        if ps and ps.get("href") and ps["label"].split()[0].strip() == code:
            return f"{SITE}/{ps['href']}"
    return f"{SITE}/problem-sets.html"


def _deadline(course, code):
    for a in course.get("coursework", {}).get("assignments", []):
        if a.get("code") == code:
            return a.get("deadline")
    return None


def build_attempt(thursday: dt.date):
    """"Attempt the question(s) we'll discuss Thursday" post, from the `discussions` manifest."""
    course = _load()
    sess = next((s for s in course["sessions"] if s["date"] == thursday.isoformat()), None)
    if not sess:
        return None
    items = [i for i in course.get("discussions", {}).get("items", [])
             if i.get("discuss") == sess.get("n")]
    if not items:
        return None
    label = ", ".join(f"{i['assignment']} {i['question']}" for i in items)
    title = f"Before Thursday's class — attempt {label}"
    paras = []
    for i in items:
        link = _ps_href(course, i["assignment"])
        name = f"{i['assignment']} {i['question']}" + (f" ({i['title']})" if i.get("title") else "")
        dl = _deadline(course, i["assignment"])
        due = (f" You don't need to submit yet — {i['assignment']} is due "
               f"{dt.date.fromisoformat(dl):%A %d %B}." if dl else "")
        paras.append(
            f"This Thursday we'll discuss <a href='{link}'>{name}</a>. Have a look and "
            f"attempt it before class so you're ready to work through it together (I'll give hints).{due}")
    paras.append("See you Thursday!")
    return {"title": title, "message": "".join(f"<p>{p}</p>" for p in paras)}


def build_handin(ref: dt.date):
    """Hand-in reminder for any PS whose deadline is within HANDIN_LOOKAHEAD days of `ref`."""
    course = _load()
    upcoming = []
    for a in course.get("coursework", {}).get("assignments", []):
        try:
            dl = dt.date.fromisoformat(a["deadline"])
        except Exception:
            continue
        if 0 <= (dl - ref).days <= HANDIN_LOOKAHEAD:
            upcoming.append((a, dl))
    if not upcoming:
        return None
    title = "Reminder: hand in " + ", ".join(a["code"] for a, _ in upcoming)
    paras = [f"Reminder: <b>{a['code']} — {a.get('topic', '')}</b> is due "
             f"<b>{dl:%A %d %B} at 23:59</b>. Hand it in via Canvas — you may work in "
             f"groups of up to three; three of five must be approved (godkjent) to sit the exam."
             for a, dl in upcoming]
    paras.append("Good luck!")
    return {"title": title, "message": "".join(f"<p>{p}</p>" for p in paras)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["attempt", "handin"], help="which announcement to build")
    ap.add_argument("--date", help="reference date YYYY-MM-DD (attempt: target Thursday; handin: run day)")
    ap.add_argument("--post", action="store_true", help="post to Canvas")
    a = ap.parse_args()
    if a.mode == "attempt":
        target = (dt.date.fromisoformat(a.date) if a.date
                  else next_weekday(dt.date.today(), 3))   # 3 = Thursday
        res = build_attempt(target)
        empty = f"attempt: no discussion question scheduled for {target} — no post."
    else:
        target = dt.date.fromisoformat(a.date) if a.date else dt.date.today()
        res = build_handin(target)
        empty = f"handin: no PS deadline within {HANDIN_LOOKAHEAD}d of {target} — no post."
    if res is None:
        print(empty)
        return
    print(f"Title: {res['title']}\n")
    print(render_plain(res["message"]))
    if a.post:
        post_announcement(COURSE_ID, res["title"], res["message"], dry_run=False)
    else:
        print("\n(dry run — pass --post to publish)")


if __name__ == "__main__":
    main()
