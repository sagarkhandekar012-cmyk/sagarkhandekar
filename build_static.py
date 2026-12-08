"""Build the static portfolio without exposing any private credentials."""
import os
import hashlib
from pathlib import Path
from urllib.parse import urlsplit
import shutil
from flask import render_template
from app import app, GITHUB

ROOT = Path(__file__).resolve().parent

def build(destination=None):
    destination = Path(destination) if destination else ROOT / "dist"
    destination.mkdir(parents=True, exist_ok=True)
    endpoint = os.getenv("PUBLIC_CONTACT_ENDPOINT", "").strip()
    sitekey = os.getenv("PUBLIC_TURNSTILE_SITEKEY", "").strip()
    url = urlsplit(endpoint)
    ready = bool(url.scheme == "https" and url.hostname and not url.username and not url.password and url.path == "/api/contact" and not url.query and not url.fragment and sitekey)
    resume = (ROOT / "resume.pdf").read_bytes()
    resume_version = hashlib.sha256(resume).hexdigest()[:8]
    with app.test_request_context("/"):
        html = render_template("index.html", github=GITHUB,
            email=os.getenv("PUBLIC_EMAIL", ""), contact_ready=ready,
            static_mode=True, resume_version=resume_version, contact_endpoint=endpoint if ready else "#contact",
            turnstile_sitekey=sitekey if ready else "")
    html = html.replace('href="/static/', 'href="./static/')
    (destination / "index.html").write_text(html, encoding="utf-8")
    shutil.copytree(ROOT / "static", destination / "static", dirs_exist_ok=True)
    (destination / "resume.pdf").write_bytes(resume)
    shutil.copyfile(ROOT / "sitemap.xml", destination / "sitemap.xml")
    shutil.copyfile(ROOT / "google5a429d88a1f95873.html", destination / "google5a429d88a1f95873.html")
    (destination / ".nojekyll").touch()
    return destination

if __name__ == "__main__":
    print("Static portfolio generated:", build())
