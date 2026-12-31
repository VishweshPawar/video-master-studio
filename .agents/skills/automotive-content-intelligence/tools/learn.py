#!/usr/bin/env python3
"""Automotive Content Intelligence memory: predictions, mistakes, experiments, decisions (db/*.json).
Self-learning mechanism of Video Master Studio, scoped to the automotive domain jewel:
topic/hook predictions, fact mistakes, Hinglish/script lessons, experiments, decisions.
  learn.py start                      open mistakes, active decisions, unjudged predictions
  learn.py add TABLE key=value ...    tables: predictions mistakes experiments decisions
  learn.py set ID key=value ...       update a row (judge a prediction: outcome=... verdict=hit|miss)
  learn.py recur ID "what happened"   mistake came back: strengthen the check
  learn.py find WORD                  search all rows
  learn.py check                      consistency check
"""
import datetime, json, os, re, sys
DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db")
NEED = dict(predictions="date topic predicted basis status",
            mistakes="date severity what cause rule check status",
            experiments="date question baseline change result verdict",
            decisions="date what why by status")
PRE = dict(predictions="AP", mistakes="AM", experiments="AX", decisions="AD")

def load(t):
    p = os.path.join(DB, t + ".json")
    return json.load(open(p, encoding="utf8")) if os.path.exists(p) else []

def save(t, rows):
    p = os.path.join(DB, t + ".json"); tmp = p + ".tmp"
    open(tmp, "w", encoding="utf8").write("[\n" + ",\n".join(" " + json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n")
    os.replace(tmp, p)

def pairs(a):
    if any("=" not in x for x in a):
        sys.exit("write key=value")
    return dict(x.split("=", 1) for x in a)

def problems(t, r):
    for k in NEED[t].split():
        if r.get(k) in (None, ""):
            yield f"{k} missing"
    if t == "predictions" and r.get("status") == "judged" and not r.get("outcome"):
        yield "judged prediction needs outcome="
    if t == "mistakes" and str(r.get("status", "")).startswith("recurring") and r.get("check") in ("", "-", None):
        yield "recurring mistake needs an automatic check"

def main(a):
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    c, a = a[0], a[1:]; today = datetime.date.today().isoformat()
    if c == "start":
        print("OPEN MISTAKES")
        for r in load("mistakes"):
            if r["status"] != "fixed":
                print(f"  {r['severity']} {r['id']} [{r['status']}] {r['what'][:100]} -> {r['rule'][:120]}")
        print("DECISIONS IN FORCE")
        for r in load("decisions"):
            if r["status"] == "active":
                print(f"  {r['id']} {r['what']}")
        print("UNJUDGED PREDICTIONS")
        for r in load("predictions"):
            if r["status"] != "judged":
                print(f"  {r['id']} {r['date']} {r['topic'][:80]} predicted={r['predicted']}")
        return
    if c == "check":
        bad = [f"{r['id']}: {p}" for t in NEED for r in load(t) for p in problems(t, r)]
        print(", ".join(f"{len(load(t))} {t}" for t in NEED), "->", "OK" if not bad else "PROBLEMS")
        [print(" ", b) for b in bad]; sys.exit(1 if bad else 0)
    if c == "find":
        for t in NEED:
            for r in load(t):
                if a[0].lower() in json.dumps(r, ensure_ascii=False).lower():
                    print(t, json.dumps(r, ensure_ascii=False))
        return
    if c == "add":
        t, r = a[0], pairs(a[1:])
        if t not in NEED:
            sys.exit(f"tables: {' '.join(NEED)}")
        p = PRE[t]
        n = max([int(x["id"][len(p):]) for x in load(t) if re.fullmatch(p + r"\d+", x["id"])] + [0]) + 1
        r = {"id": f"{p}{n:02}", "date": today,
             **({"status": "open"} if t in ("predictions", "mistakes") else {"status": "active"} if t == "decisions" else {}), **r}
        e = list(problems(t, r))
        if e:
            sys.exit("not saved: " + "; ".join(e))
        save(t, load(t) + [r]); print("saved", r["id"]); return
    if c in ("set", "recur"):
        for t in NEED:
            rows = load(t); r = next((x for x in rows if x["id"] == a[0]), None)
            if not r:
                continue
            if c == "recur":
                n = int((re.search(r"\d+", r["status"]) or [1])[0]) + 1
                r.update(status=f"recurring {n}", note=(r.get("note", "") + f" | {today}: {a[1]}").strip(" |"))
                print(f"{a[0]} came back ({n}). Rule too weak — strengthen check: {r['check']}")
            else:
                r.update(pairs(a[1:]))
                e = list(problems(t, r))
                if e:
                    sys.exit("not saved: " + "; ".join(e))
            save(t, rows); print("saved", a[0]); return
        sys.exit("no such id")
    sys.exit(__doc__)

if __name__ == "__main__":
    main(sys.argv[1:])
