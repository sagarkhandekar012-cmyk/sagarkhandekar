import os
import re
import secrets
import time
from flask import Flask, render_template, request, session, flash, redirect, url_for
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
import requests

load_dotenv()
app = Flask(__name__)
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
    MAX_CONTENT_LENGTH=16384, SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("RENDER") == "true")
limiter = Limiter(get_remote_address, app=app, storage_uri="memory://", default_limits=[])
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
GITHUB = "https://github.com/sagarkhandekar012-cmyk"
SKILLS = {
    "Quality engineering": ["Functional testing", "Regression & retesting", "Smoke & sanity", "Test design", "Defect lifecycle", "Web & mobile QA"],
    "Automation": ["Playwright", "TypeScript", "Selenium WebDriver", "Java", "TestNG", "Page Object Model"],
    "API & performance": ["Postman", "API assertions", "Request chaining", "Basic SQL", "k6 — learning"],
    "AI & delivery": ["Playwright MCP", "Copilot Agent", "Git / GitHub", "GitHub Actions", "Jira", "OWASP ZAP — exploring"]
}
PROJECTS = [
    ("AI-assisted browser testing", "Playwright MCP experiments, verified browser interactions and maintainable Page Objects.", "Playwright · MCP · TypeScript", None),
    ("Playwright automation", "Browser automation practice and end-to-end testing.", "Playwright · E2E", GITHUB + "/readyPlaywright-"),
    ("WhatsApp Web testing", "Pre-login browser checks, navigation and QR visibility automation.", "Selenium · Java · TestNG", GITHUB + "/webwhatsapptest"),
    ("Manual QA casebook", "Structured test cases for web application behavior and validation.", "Manual QA · Test design", GITHUB + "/manual_testcases_on_bigsunpage"),
    ("Performance testing lab", "Exploring load testing and performance checks.", "k6 · Learning", GITHUB + "/K6_loadTesting")
]

@app.get("/")
def home():
    session.setdefault("csrf", secrets.token_urlsafe(32))
    return render_template("index.html", skills=SKILLS, projects=PROJECTS, github=GITHUB,
        email=os.getenv("PUBLIC_EMAIL", ""), contact_ready=bool(os.getenv("WEB3FORMS_ACCESS_KEY")),
        csrf=session["csrf"])

@app.post("/contact")
@limiter.limit("5 per minute; 20 per hour")
def contact():
    def finish(message, category="error"):
        flash(message, category)
        return redirect(url_for("home", _anchor="contact"), code=303)
    if not session.get("csrf") or not secrets.compare_digest(session["csrf"], request.form.get("csrf", "")):
        return finish("Session expired. Please try again.")
    if request.form.get("website"):
        return finish("Unable to submit this request.")
    name, email, subject, message = (request.form.get(k, "").strip() for k in ("name", "email", "subject", "message"))
    if not (1 <= len(name) <= 100 and len(email) <= 254 and EMAIL.fullmatch(email)
            and 1 <= len(subject) <= 150 and 10 <= len(message) <= 3000
            and not any(c in email+subject+name for c in "\r\n")):
        return finish("Please enter valid details and a message of 10–3000 characters.")
    key = os.getenv("WEB3FORMS_ACCESS_KEY")
    if not key:
        return finish("The contact form is not configured yet. Please use direct email or GitHub.")
    try:
        response = requests.post("https://api.web3forms.com/submit", json={
            "access_key": key, "name": name, "email": email, "subject": "Portfolio: " + subject,
            "message": message, "from_name": "Portfolio contact", "botcheck": ""
        }, timeout=12)
        if response.ok and response.json().get("success") is True:
            return finish("Your message has been submitted. Thank you!", "success")
    except (requests.RequestException, ValueError):
        pass
    return finish("Message could not be submitted. Please retry or use direct email.")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.after_request
def headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; img-src 'self' data:; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
    return response

if __name__ == "__main__":
    app.run()
