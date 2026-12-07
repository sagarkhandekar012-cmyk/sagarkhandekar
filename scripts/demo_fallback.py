"""Publish the portfolio without a broken video when recording fails."""
from pathlib import Path
import re

path = Path("dist/index.html")
html = path.read_text(encoding="utf-8")
html, count = re.subn(r'<video class="demo-video"[\s\S]*?</video><p class="muted small">[\s\S]*?</p><a class="button" href="./media/playwright-demo.webm">Open recording ↗</a>', '<p class="muted small">The latest browser recording is unavailable. The demo test code and Playwright project remain accessible below.</p>', html, count=1)
if count != 1:
    raise RuntimeError("Demo video markup not found")
path.write_text(html, encoding="utf-8")
video = Path("dist/media/playwright-demo.webm")
if video.exists():
    video.unlink()
