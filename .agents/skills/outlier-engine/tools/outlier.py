#!/usr/bin/env python3
"""Outlier scoring: rank videos by multiple over their own channel's median views.
  outlier.py score collected.json [--min 2.0] [--json]
  outlier.py collect <channel_url> [--limit 30]   (yt-dlp metadata -> JSON on stdout)
Input rows: {channel,title,views,url,duration?,published_at?,likes?,comments?,subscribers?}
"""
import datetime, json, statistics, subprocess, sys, os

def score(rows, minimum=2.0):
    by = {}
    for r in rows:
        if r.get("views") is not None:
            by.setdefault(r.get("channel", "?"), []).append(r)
    out, skipped = [], []
    today = datetime.date.today()
    for ch, vids in by.items():
        if len(vids) < 4:
            skipped.append(ch); continue
        median = statistics.median(v["views"] for v in vids)
        hits = sum(1 for v in vids if median and v["views"] / median >= 2)
        for v in vids:
            mult = v["views"] / median if median else 0
            if mult < minimum:
                continue
            vel = eng = brk = None
            if v.get("published_at"):
                try:
                    d = datetime.date.fromisoformat(str(v["published_at"])[:10])
                    vel = round(v["views"] / max((today - d).days, 1))
                except ValueError:
                    pass
            if v.get("likes") is not None or v.get("comments") is not None:
                eng = round(((v.get("likes") or 0) + (v.get("comments") or 0)) / max(v["views"], 1), 4)
            if v.get("subscribers"):
                brk = round(v["views"] / v["subscribers"], 2)
            out.append({**v, "channel_median": median, "multiple": round(mult, 2),
                        "velocity_per_day": vel, "engagement_rate": eng, "views_per_sub": brk,
                        "channel_hit_rate": round(hits / len(vids), 2), "channel_sample": len(vids)})
    return sorted(out, key=lambda x: -x["multiple"]), skipped

def collect(url, limit=30):
    yt = os.path.expanduser("~/workspace/tools/yt-dlp-venv/bin/yt-dlp")
    cmd = [yt if os.path.exists(yt) else "yt-dlp", "--flat-playlist", "-J",
           "--playlist-end", str(limit), url]
    data = json.loads(subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout)
    rows = []
    for e in data.get("entries") or []:
        rows.append({"channel": e.get("channel") or data.get("channel") or data.get("title"),
                     "title": e.get("title"), "views": e.get("view_count"),
                     "url": e.get("url") or (f"https://www.youtube.com/watch?v={e['id']}" if e.get("id") else None),
                     "duration": e.get("duration")})
    return rows

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if a[0] == "collect":
        limit = int(a[a.index("--limit") + 1]) if "--limit" in a else 30
        print(json.dumps(collect(a[1], limit), indent=1, ensure_ascii=False)); sys.exit()
    if a[0] == "score":
        minimum = float(a[a.index("--min") + 1]) if "--min" in a else 2.0
        rows = json.load(open(a[1], encoding="utf8"))
        ranked, skipped = score(rows, minimum)
        if "--json" in a:
            print(json.dumps({"outliers": ranked, "skipped_channels_under_4_videos": skipped}, indent=1, ensure_ascii=False))
        else:
            for r in ranked:
                print(f"{r['multiple']:>6}x  {r['views']:>10,} views (median {r['channel_median']:,.0f}, "
                      f"hit-rate {r['channel_hit_rate']:.0%})  {r['channel']} — {r['title']}")
                print(f"        {r.get('url') or ''}  velocity/day={r['velocity_per_day']} engagement={r['engagement_rate']}")
            if skipped:
                print(f"skipped (<4 videos, median meaningless): {', '.join(skipped)}")
        sys.exit()
    sys.exit(__doc__)
