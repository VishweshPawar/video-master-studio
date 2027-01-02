# Outlier Engine — standalone, self-improving

Built 2026-12-31 for Vishwesh. **Linked into Video Master Studio** (universal video skill) as its research arm — see video_master/references/outlier-engine.md; standalone use for any niche still allowed. NOT tied to automotive: any niche, any creator, YouTube primary, Instagram/TikTok public metrics where available. Automotive use plugs in via automotive_content; the engine itself stays generic and portable (plain markdown + JSON + Python stdlib).

## Why
Raw views rank channel size, not ideas. An outlier is a video that beat **its own channel's baseline**. This engine computes that, stores baselines over time, predicts, then checks its own predictions and learns.

## Method (references/method.md)
- Collect ≥4 (ideally 20–30) recent comparable videos per channel: title, views, url, duration, published_at, likes, comments, subscribers.
- Sources, in order: YouTube Data API (free quota, key via secure flow) → yt-dlp `--flat-playlist -J` metadata (installed) → youtube-agent-skill yt-viral input format → manual/public listings. Public data only; never logged-in scraping; never invent metrics.
- Score: `multiple = views / channel median views`; `velocity = views / days since publish`; `breakout = views / subscribers`; `engagement = (likes+comments)/views`. Rank by multiple, sanity-check with velocity (old videos inflate multiple).
- Separate **viral outliers** (one video, high multiple) from **consistent creators** (high median + high % videos >2× median).
- Keyword demand proxies (labelled estimates, never fake volume): Google Trends relative interest, YouTube autocomplete, top-result velocity, competition count.

## Tools
- `tools/outlier.py score collected.json [--min 2.0] [--json]` — ranked outlier table.
- `tools/outlier.py collect <channel_url> [--limit 30] > collected.json` — yt-dlp metadata collection.
- `tools/learn.py start|add|set|recur|find|check` — the memory (below). Run `learn.py start` before every research job.

## Self-improving loop (pattern reused from video_master's learning system)
Databases in `db/`: `predictions` (what we forecast + outcome), `mistakes` (what broke, cause, rule, automatic check), `experiments` (scoring-weight changes), `decisions` (rules in force).
1. Before research: `learn.py start` — read open mistakes, active decisions, unjudged predictions.
2. Every recommendation logs a prediction: topic, predicted multiple/score, basis, date. No prediction, no recommendation.
3. When outcomes arrive (our upload numbers, or the outlier's later performance): fill `outcome`, judge hit/miss honestly.
4. Miss → root cause → mistake row with a **check**, not just a sentence. Same mistake twice → `learn.py recur` → strengthen the check/weight.
5. Scoring weights change only via `experiments`: baseline, change, result on ≥10 judged predictions, adopted/rejected. One video never changes a rule.
6. Monthly calibration: predicted vs actual; if systematically over/under, adjust via experiment. Retire rules that stop helping; database keeps history.
7. Never leave a lesson only in chat.

## Guardrails
- Label estimates vs measured; private analytics are unavailable unless Vishwesh supplies/connects them.
- Correlation ≠ causation: title-formula matches are hypotheses.
- Respect platform terms/rate limits; stop on blocks, don't rotate around them.
- Publishing stays approval-controlled; this engine only researches and predicts.

## Format intelligence (Universal Viral Storytelling Engine, Vishwesh 2027-01-02)
Standing prompt: `.agents/skills/universal-viral-storytelling/PROMPT.md`; engine: `video-master/references/universal-viral-storytelling-engine.md`. Content discovery is supply vs demand; the market is often the FORMAT, not the niche. Every research job also reports formats attracting disproportionate attention, small creators beating their baseline, demand with thin quality competition, cross-niche patterns worth transferring, improvable formats, and emerging opportunities. Each recommendation declares its route — BEST VERSION / FORMAT TRANSFER / SCALE. Evidence and hypothesis stay labelled; never invent views, statistics or market gaps. Prediction logged before posting, judged on the metric named in advance.
