# Problems, and rebuilding

## Missing something?
| Message | Do |
|---|---|
| `playwright` or Chromium not found | `bash setup.sh` again (not needed in Claude cloud containers: it is there already) |
| rubberband missing | `apt-get install ffmpeg` of the distribution (static builds often lack it) |
| MISSING / CHANGED from `assets.py` | restore as printed, see `ASSETS.md` |
| model checksum wrong | delete the folder named in the message, run setup again |
| A test fails | read `tests/out/NAME.log`; for pictures look at `tests/out/compare.jpg` (above = approved, below = now) |

## Rebuild everything from the sources
| What | Command | Time, 4 cores |
|---|---|---|
| Benchmark, small | part of `tests/run_all.sh` | under 1 min |
| Benchmark, full size | `cd studio/engine && node render.mjs --ep ../episodes/bench --workers 3 --out ../out/bench.mp4 --audio ../episodes/bench/mix.wav` after `bash sound/build.sh bench` | 4 min |
| Nine Mountains, small, to prove that it builds | `SCALE=.3 bash videos/nine-mountains/rebuild.sh` | 6.5 min (measured) |
| Nine Mountains, full size | `bash videos/nine-mountains/rebuild.sh` | about 20-25 min |
| Shorter | pictures only. Its voice files were never saved in the repo, so its sound cannot be rebuilt | - |

A rebuild measures the words again: it rewrites some tracked files of `nine` with line starts that differ by up to 0.01 s. `git checkout studio` brings the released numbers back. After a change only the changed pieces are drawn again (one shot of the benchmark: 2 of 8 pieces).
