# Release, compare, go back

Versions: 0.0.x wording and fixes · 0.x.0 new or changed rule, setting or check · x.0.0 new way of working.

## Checklist
- [ ] `bash tests/run_all.sh`: ALL TESTS PASS
- [ ] Pictures changed on purpose? `tests/out/compare.jpg` looked at, he has seen it, then `tests/regress.py --accept "why" --owner "his words"`
- [ ] Settings changed only through `quality_lock.py`
- [ ] `learn.py check` OK, lessons of the last job are in
- [ ] `VERSION` and `CHANGELOG.md` agree
- [ ] Commit, `git tag vX.Y.Z`, push the branch. Push the tag too; a cloud session may be refused (403, as on 27 Dec 2026). Then add the commit to the table below and tell the owner
- [ ] `bash tools/package.sh`, unzip the ZIP in an empty folder, setup and tests there
- [ ] Changed skills saved to the account again

## Go back
TAG in this table = the tag, or the commit when the tag is not on GitHub:

| Version | Commit |
|---|---|
| 4.0.0 | first commit here: `git log --reverse` |

Older versions (2.0.0 to 3.1.0) are in the old repository `roblox-video-master-production-skill`.

Add a line for each release right after its commit (`VERSION` changes earlier, so its history does not show the finished state).

| What got worse | Do |
|---|---|
| a setting | `quality_lock.py rollback VERSION --reason "..."` |
| one file | `git checkout TAG -- path` |
| everything | `git checkout TAG` |
| pictures only | baselines are in git: `git checkout TAG -- tests/baseline` |
Afterwards run the tests and write the reason with `learn.py add mistakes`.
