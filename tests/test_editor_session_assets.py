"""The shared editor client must ship and load before either feature client."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.request import Request, urlopen

import conversion_editor
from conversion_jobs import ConversionJobs
import interval_analysis


class EditorSessionAssetTests(unittest.TestCase):
    def request(self, server, route):
        with urlopen(Request(server.origin + route,
                             headers={'X-Editor-Token': server.token}), timeout=10) as response:
            return response.read().decode()

    def assert_asset_order(self, server, app_path):
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join, 3)
        self.addCleanup(server.shutdown)
        html = self.request(server, '/')
        self.assertLess(html.index('/session.js'), html.index(app_path))
        self.assertIn('const EditorSession', self.request(server, '/session.js'))
        self.assertIn('EditorSession', self.request(server, app_path))

    def test_both_live_servers_publish_dependency_before_feature_client(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            jobs = ConversionJobs([], conversion_editor.effects.DEFAULT_CONFIG, root / 'jobs')
            self.assert_asset_order(conversion_editor.EditorServer(jobs), '/editor.js')
            self.assert_asset_order(interval_analysis.IntervalServer(root / 'sessions'), '/app.js')

    def test_built_bundle_contains_shared_editor_client(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory) / 'Performance Audio.test.app'
            result = subprocess.run(
                [sys.executable, str(root / 'scripts/build_performance_audio_app.py'), '--output', str(app)],
                cwd=root, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            resources = app / 'Contents/Resources'
            self.assertTrue((resources / 'editor-session.js').is_file())
            stable_entries = {
                'performance_audio.py', 'convert_video.py', 'conversion_editor.py',
                'bpm_over_time.py', 'rhythm_practice.py', 'interval_analysis.py',
                'temp_card_printer.py',
            }
            self.assertEqual(
                {path.name for path in resources.iterdir()} & stable_entries,
                stable_entries,
            )
            for name, app_path in (('conversion_editor.html', '/editor.js'),
                                   ('interval_analysis.html', '/app.js')):
                html = (resources / name).read_text()
                self.assertLess(html.index('/session.js'), html.index(app_path))


if __name__ == '__main__':
    unittest.main()
