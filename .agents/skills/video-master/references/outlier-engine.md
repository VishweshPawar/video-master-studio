# Outlier Engine — part of Video Master Studio (universal)
Linked 2026-12-31 on Vishwesh's instruction. Video Master is universal (any video, long or short, any niche); outlier research is its research arm, not a separate silo.
- Engine: `~/workspace/custom-skills/outlier_engine/` — `tools/outlier.py` (multiple-over-median, velocity, breakout, engagement; yt-dlp collect), `tools/learn.py` (predictions/mistakes/experiments/decisions), method in its references/method.md.
- Workflow hook: Step 1 Research (workflows/research.md) uses outlier_engine to find/validate topics and competitor outliers before the three pitches. Every topic recommendation logs a prediction in outlier_engine db/predictions.json.
- Learning hook: Step 9 Learn judges predictions against real numbers (workflows/performance-learning.md); misses become outlier_engine mistake rows, production lessons stay in video_master db/. Both learn.py `start` outputs are read before a video job.
- Standalone use still allowed for non-video research; databases remain separate but cross-referenced by topic/video title.
