"""The warning about work that is not in main: a side branch is listed, a merged one is not."""
import pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / '.agents/skills/video-master/tools'))
from learn import side_branches
with tempfile.TemporaryDirectory() as d:
    git = lambda c, *a: subprocess.run(['git', '-C', c, '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', *a], check=True, capture_output=True)
    src, dst = f'{d}/src', f'{d}/dst'
    subprocess.run(['git', 'init', '-q', '-b', 'main', src], check=True)
    git(src, 'commit', '-q', '--allow-empty', '-m', 'a'); git(src, 'branch', 'merged'); git(src, 'checkout', '-q', '-b', 'side'); git(src, 'commit', '-q', '--allow-empty', '-m', 'b'); git(src, 'checkout', '-q', 'main')
    subprocess.run(['git', 'clone', '-q', src, dst], check=True)
    assert side_branches(dst) == ['origin/side'], side_branches(dst)
    assert side_branches(d) == []   # not a repository, as in a ZIP copy
print('PASS side branches are listed')
