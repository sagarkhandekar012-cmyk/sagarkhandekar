"""Render the Flask portfolio to static files for GitHub Pages."""
import os
from pathlib import Path
import shutil

from flask import render_template
from app import app, GITHUB

ROOT = Path(__file__).resolve().parent

def build(destination=None):
    destination = Path(destination) if destination else ROOT / "dist"
    destination.mkdir(parents=True, exist_ok=True)
    form_key = os.getenv("PUBLIC_WEB3FORMS_KEY", "").strip()
    email = os.getenv("PUBLIC_EMAIL", "").strip()
    with app.test_request_context("/"):
        html = render_template("index.html", github=GITHUB, email=email,
                               contact_ready=bool(form_key), static_mode=True,
                               public_form_key=form_key)
    # Relative paths work under the GitHub Pages repository subdirectory.
    html = html.replace('href="/static/', 'href="./static/')
    (destination / "index.html").write_text(html, encoding="utf-8")
    shutil.copytree(ROOT / "static", destination / "static", dirs_exist_ok=True)
    (destination / ".nojekyll").touch()
    return destination

if __name__ == "__main__":
    print("Static portfolio generated:", build())
