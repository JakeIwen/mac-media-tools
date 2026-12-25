#!/usr/bin/env python3
"""Run the generated-media and browser-logic suites, stopping on failure."""
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
BTT_MENU_TEST = Path('scripts/macbook/tests/test_tools_menu_item.cjs')


def find_btt_menu_test():
    """Locate the test in the scripts repo, which sits beside the main checkout."""
    # A linked worktree's own neighbours are other worktrees, so ask git for
    # the main checkout; a copy without git metadata only has its own parent.
    parents = [ROOT.parent]
    try:
        git = subprocess.run(
            ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'],
            cwd=ROOT, capture_output=True, text=True)
    except OSError:
        pass
    else:
        if git.returncode == 0:
            parents.insert(0, Path(git.stdout.strip()).parent.parent)
    candidates = list(dict.fromkeys(parent / BTT_MENU_TEST for parent in parents))
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise SystemExit('FAIL: the BTT menu test in the scripts repo was not found. Looked for:\n  '
                     + '\n  '.join(map(str, candidates)))


def main():
    btt_menu_test = find_btt_menu_test()
    environment = dict(os.environ)
    environment['PYTHONPATH'] = str(ROOT / 'scripts')
    commands = [
        [sys.executable, '-B', '-m', 'unittest', 'discover', '-f', '-s', 'tests'],
        ['node', '--test', 'tests/test_rhythm_core.cjs', 'tests/test_interval_ui.cjs'],
        ['node', '--check', 'scripts/interval_analysis.js'],
        ['node', '--check', 'scripts/interval_charts.js'],
        ['node', '--test', str(btt_menu_test)],
    ]
    for command in commands:
        print('RUN ' + ' '.join(command), flush=True)
        result = subprocess.run(command, cwd=ROOT, env=environment)
        if result.returncode:
            return result.returncode
    print('PASS: all media-tool suites completed.', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
