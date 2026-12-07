# Sagar Khandekar — QA Portfolio

A responsive Python / Flask portfolio for software testing, automation and AI-assisted QA. No paid frontend libraries, database or custom domain required.

## Run locally

Python 3.11+ recommended.

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env and set the values
python app.py
```

Open http://127.0.0.1:5000.

## Separate communication flows

- Direct email: set PUBLIC_EMAIL to an address you agree to publish. Visitors use their email application.
- Website contact form: create a free access key at https://web3forms.com/ for your inbox, then set WEB3FORMS_ACCESS_KEY. The Flask backend forwards validated submissions to the service. No key in HTML. Delivery must be tested after configuration.
- Generate SECRET_KEY using python -c "import secrets; print(secrets.token_hex(32))". Keep .env private.

The site works without either contact setting; unavailable features clearly indicate this. Rate limiting is in-memory and intended for a single-process personal site; it resets when the service restarts. For higher traffic use shared rate limiting and stronger bot protection.

## Free hosting

Use https://render.com/ and connect this repository as a Python web service or Blueprint using render.yaml. Select the Free instance, set environment variables, then deploy. Free plans have limits and may sleep; check current terms before deploying. No paid resources are specified.

## Tests

```sh
python -m unittest discover -s tests -v
```

The tests mock email delivery; they do not send real messages. Verify real delivery after deploying and configuring the key.

## Privacy

Only public repository links are shown. Private project code and client information are not published. Contact submission data goes to Web3Forms for delivery when configured.
