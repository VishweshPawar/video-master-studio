# Outlier Engine Skill

A standalone, self-improving agent skill for finding viral outlier videos/posts in any niche. Raw views rank channel size, not ideas — an outlier beat its own channel's baseline.

## Method
Collect >=4 (ideally 20-30) recent comparable videos per channel (title, views, url, duration, published_at, likes, comments, subscribers) from public sources (YouTube Data API, yt-dlp metadata, manual listings). Score: multiple = views/channel median, velocity = views/days, breakout = views/subscribers, engagement = (likes+comments)/views. Separates viral outliers from consistent creators. Demand proxies (Trends, autocomplete) are labelled estimates, never fake volume.

## Tools
- `python3 tools/outlier.py score collected.json [--min 2.0] [--json]`
- `python3 tools/outlier.py collect <channel_url> [--limit 30] > collected.json` (needs yt-dlp)
- `python3 tools/learn.py start|add|set|recur|find|check` — prediction/mistake/experiment/decision memory. Every recommendation logs a prediction; scoring weights change only via experiments on >=10 judged predictions.

Plain markdown + JSON + Python stdlib. Databases ship empty.
