import tempfile
import unittest
from build_static import build

class DashboardTests(unittest.TestCase):
    def test_dashboard_assets_and_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build(tmp)
            html = (out / "index.html").read_text(encoding="utf-8")
            for expected in ('id="qa-lab"', 'id="run-checks"', 'id="repo-search"', 'src="./static/dashboard.js"', 'href="./static/dashboard.css"'):
                self.assertIn(expected, html)
            self.assertEqual(html.count("data-check="), 5)
            self.assertTrue((out / "static" / "dashboard.js").exists())
            self.assertTrue((out / "static" / "dashboard.css").exists())
