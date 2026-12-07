import tempfile
import unittest
from unittest.mock import patch
from build_static import build

class PagesTests(unittest.TestCase):
    def test_static_build(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {
            "PUBLIC_EMAIL": "qa@example.com", "PUBLIC_WEB3FORMS_KEY": "public-test-key"
        }):
            out = build(temp)
            html = (out / "index.html").read_text(encoding="utf-8")
            for expected in ("1 year", "300+", 'href="./static/style.css"',
                             'href="./static/portfolio.css"', 'href="./"',
                             'mailto:qa@example.com', 'action="https://api.web3forms.com/submit"',
                             'name="access_key" value="public-test-key"'):
                self.assertIn(expected, html)
            self.assertNotIn('name="csrf"', html)
            self.assertNotIn('action="/contact"', html)
            self.assertTrue((out / "static" / "style.css").is_file())
            self.assertTrue((out / ".nojekyll").is_file())

    def test_unconfigured_form(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {"PUBLIC_WEB3FORMS_KEY": ""}):
            html = (build(temp) / "index.html").read_text(encoding="utf-8")
            self.assertIn("Message delivery is not yet configured", html)
            self.assertIn("disabled>Send message", html)

if __name__ == "__main__":
    unittest.main()
