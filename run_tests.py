#!/usr/bin/env python3
"""Run the generated-media and browser-logic suites, stopping on failure."""
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def main():
    environment = dict(os.environ)
    environment['PYTHONPATH'] = str(ROOT / 'scripts')
    commands = [
        [sys.executable, '-B', '-m', 'unittest', 'discover', '-f', '-s', 'tests'],
        ['node', '--test', 'tests/test_rhythm_core.cjs', 'tests/test_interval_ui.cjs'],
        ['node', '--check', 'scripts/interval_analysis.js'],
        ['node', '--check', 'scripts/interval_charts.js'],
        ['node', '--test', str(ROOT.parent / 'scripts/macbook/tests/test_tools_menu_item.cjs')],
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
