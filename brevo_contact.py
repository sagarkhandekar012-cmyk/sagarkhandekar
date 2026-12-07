"""Brevo delivery for a static portfolio. All credentials remain server-side."""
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

def send_message(fields):
    name, email, subject, message, company, phone = fields
    response = requests.post("https://api.brevo.com/v3/smtp/email",
        headers={"api-key": os.environ["BREVO_API_KEY"], "accept": "application/json"},
        json={"sender": {"name": "Portfolio contact", "email": os.environ["BREVO_SENDER_EMAIL"]},
              "to": [{"email": os.environ["BREVO_RECIPIENT_EMAIL"]}],
              "replyTo": {"email": email, "name": name},
              "subject": "Portfolio: " + subject,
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
        check = requests.post("https://challenges.cloudflare.com/turnstile/v0/siteverify",
            data={"secret": os.environ["TURNSTILE_SECRET"], "response": token}, timeout=8)
        result = check.json()
        if not check.ok or result.get("success") is not True or result.get("hostname") != HOSTNAME or result.get("action") != "portfolio_contact":
            return jsonify(error="Security check failed. Please try again."), 400
        if send_message(fields):
            return jsonify(success=True), 200
    except (requests.RequestException, ValueError):
        pass
    return jsonify(error="Message could not be sent. Please retry or use direct email."), 502
