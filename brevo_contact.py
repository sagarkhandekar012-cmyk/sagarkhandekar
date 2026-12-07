"""Brevo delivery for a static portfolio. All credentials remain server-side."""
import base64
import binascii
import os
import re
import requests
from flask import Blueprint, request, jsonify

contact_api = Blueprint("contact_api", __name__)
ORIGIN = "https://sagarkhandekar012-cmyk.github.io"
HOSTNAME = "sagarkhandekar012-cmyk.github.io"
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")

def credentials_ready():
    return all(os.getenv(k) for k in ("BREVO_API_KEY", "BREVO_SENDER_EMAIL", "BREVO_RECIPIENT_EMAIL"))

def validate_fields(data):
    if not isinstance(data, dict) or data.get("website"):
        return None
    fields = [data.get(k, "") for k in ("name", "email", "subject", "message")]
    if not all(isinstance(v, str) for v in fields):
        return None
    name, email, subject, message = (v.strip() for v in fields)
    if not (1 <= len(name) <= 100 and len(email) <= 254 and EMAIL.fullmatch(email)
        and 1 <= len(subject) <= 150 and 10 <= len(message) <= 3000
        and not any(c in name+email+subject for c in "\r\n")):
        return None
    company, phone = data.get("company", ""), data.get("phone", "")
    if not isinstance(company, str) or not isinstance(phone, str):
        return None
    company, phone = company.strip(), phone.strip()
    if len(company) > 120 or any(c in company for c in "\r\n") or not re.fullmatch(r"[+0-9 ().-]{7,30}", phone) or not 7 <= len(re.sub(r"\D", "", phone)) <= 15:
        return None
    return name, email, subject, message, company, phone

MAX_FILE = 5 * 1024 * 1024

def validate_attachment(value):
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("Invalid attachment")
    name, encoded = value.get("name"), value.get("content")
    if not isinstance(name, str) or not isinstance(encoded, str) or len(name) > 180 or re.search(r"[\\/\x00-\x1f\x7f]", name):
        raise ValueError("Invalid attachment")
    ext = name.rsplit(".", 1)[-1].lower()
    if ext not in ("pdf", "doc", "docx") or len(encoded) > 4 * ((MAX_FILE + 2) // 3):
        raise ValueError("Invalid attachment")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError("Invalid attachment")
    signatures = {"pdf": b"%PDF-", "docx": b"PK\x03\x04", "doc": b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"}
    if not raw or len(raw) > MAX_FILE or not raw.startswith(signatures[ext]):
        raise ValueError("Invalid attachment")
    return {"name": re.sub(r"[^\w .()\-]", "_", name), "content": encoded}

def send_message(fields, attachment=None):
    name, email, subject, message, company, phone = fields
    response = requests.post("https://api.brevo.com/v3/smtp/email",
        headers={"api-key": os.environ["BREVO_API_KEY"], "accept": "application/json"},
        json={"sender": {"name": "Portfolio contact", "email": os.environ["BREVO_SENDER_EMAIL"]},
              "to": [{"email": os.environ["BREVO_RECIPIENT_EMAIL"]}],
              "replyTo": {"email": email, "name": name},
              "subject": "Portfolio: " + subject,
              **({"attachment": [attachment]} if attachment else {}),
              "textContent": "Name: " + name + "\nEmail: " + email + "\nCompany: " + (company or "Not provided") + "\nPhone: " + phone + "\n\n" + message},
        timeout=12)
    return response.status_code == 201

@contact_api.after_request
def cors(response):
    if request.headers.get("Origin") == ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = ORIGIN
        response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Vary"] = "Origin"
    response.headers["Cache-Control"] = "no-store"
    return response

@contact_api.route("/api/contact", methods=["POST", "OPTIONS"])
def submit():
    if request.headers.get("Origin") != ORIGIN:
        return jsonify(error="Origin not allowed."), 403
    if request.method == "OPTIONS":
        return "", 204
    data = request.get_json(silent=True)
    fields = validate_fields(data)
    if not fields:
        return jsonify(error="Please check your details and message length."), 400
    token = data.get("token")
    if not isinstance(token, str) or not 1 <= len(token) <= 2048:
        return jsonify(error="Please complete the security check."), 400
    if not credentials_ready() or not os.getenv("TURNSTILE_SECRET"):
        return jsonify(error="Online messaging is unavailable. Please use direct email."), 503
    try:
        file = validate_attachment(data.get("attachment"))
    except ValueError:
        return jsonify(error="Invalid attachment. Use one PDF, DOC or DOCX file up to 5 MB."), 400
    try:
        check = requests.post("https://challenges.cloudflare.com/turnstile/v0/siteverify",
            data={"secret": os.environ["TURNSTILE_SECRET"], "response": token}, timeout=8)
        result = check.json()
        if not check.ok or result.get("success") is not True or result.get("hostname") != HOSTNAME or result.get("action") != "portfolio_contact":
            return jsonify(error="Security check failed. Please try again."), 400
        if send_message(fields, file):
            return jsonify(success=True, attachment_accepted=bool(file)), 200
    except (requests.RequestException, ValueError):
        pass
    return jsonify(error="Message could not be sent. Please retry or use direct email."), 502
