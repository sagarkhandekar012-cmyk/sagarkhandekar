import base64
import os
import re
import secrets
import time
from flask import Flask, render_template, request, session, flash, redirect, url_for, send_file
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
import requests
from babel import Locale
import phonenumbers
from brevo_contact import contact_api, credentials_ready, validate_fields, send_message, validate_attachment, MAX_FILE

load_dotenv()
app = Flask(__name__)
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
    MAX_CONTENT_LENGTH=4 * ((MAX_FILE + 2) // 3) + 32768, SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("RENDER") == "true")
limiter = Limiter(get_remote_address, app=app, storage_uri="memory://", default_limits=[])
app.register_blueprint(contact_api)
limiter.limit("30 per hour; 100 per day", key_func=lambda: "portfolio-global", methods=["POST"])(app.view_functions["contact_api.submit"])
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
GITHUB = "https://github.com/sagarkhandekar012-cmyk"

@app.context_processor
def inject_country_options():
    return {"country_options": COUNTRY_OPTIONS}

_NAMES = Locale("en").territories
COUNTRY_OPTIONS = sorted(((region, _NAMES.get(region, region), "+" + str(phonenumbers.country_code_for_region(region))) for region in phonenumbers.SUPPORTED_REGIONS), key=lambda item: (item[0] != "IN", item[1].casefold()))
CALLING_CODES = {code for _, _, code in COUNTRY_OPTIONS}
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
        email=os.getenv("PUBLIC_EMAIL", ""), contact_ready=credentials_ready() and os.getenv("RENDER") != "true",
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
    data = request.form.to_dict()
    if data.get("country_code"):
        code = data["country_code"].strip()
        national = data.get("phone", "").strip()
        if code not in CALLING_CODES or not re.fullmatch(r"[0-9 ().-]+", national):
            return finish("Please enter a valid country code and phone number.")
        data["phone"] = code + re.sub(r"\D", "", national)
    fields = validate_fields(data)
    if not fields:
        return finish("Please enter valid details, phone number and a message of 10–3000 characters.")
    if not credentials_ready() or os.getenv("RENDER") == "true":
        return finish("Please use the public portfolio contact form or direct email.")
    try:
        uploaded = request.files.get("attachment")
        file = None
        if uploaded and uploaded.filename:
            raw = uploaded.stream.read(MAX_FILE + 1)
            if len(raw) > MAX_FILE:
                raise ValueError("File too large")
            file = validate_attachment({"name": uploaded.filename, "content": base64.b64encode(raw).decode("ascii")})
    except ValueError:
        return finish("Invalid attachment. Use one PDF, DOC or DOCX file up to 5 MB.")
    try:
        if send_message(fields, file):
            return finish("Your message has been submitted. Thank you!", "success")
    except (requests.RequestException, ValueError):
        pass
    return finish("Message could not be submitted. Please retry or use direct email.")

@app.get("/resume.pdf")
def resume_pdf():
    return send_file("resume.pdf", mimetype="application/pdf", as_attachment=True, download_name="Sagar_Khandekar_Resume.pdf")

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
