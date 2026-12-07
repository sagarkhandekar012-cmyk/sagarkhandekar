# Sagar Khandekar — QA Portfolio

Python / Flask and Jinja static portfolio. The public site is hosted at https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/.

## Brevo contact form — one-time activation

1. In Brevo, create a private API key in Settings > SMTP & API. Never commit it or put it in GitHub Pages variables.
2. In Cloudflare Turnstile, create a free Managed widget for hostname sagarkhandekar012-cmyk.github.io. Keep its secret private; its sitekey is public.
3. In Render, create a Blueprint from this repository and select the Free instance specified by render.yaml. Enter BREVO_API_KEY and TURNSTILE_SECRET in the secure environment prompts. The verified sender and fixed recipient default to the portfolio owner's email. No arbitrary recipients are accepted.
4. In repository Settings > Secrets and variables > Actions > Variables, create PUBLIC_CONTACT_ENDPOINT with your actual Render HTTPS service URL followed by /api/contact, and PUBLIC_TURNSTILE_SITEKEY with the public sitekey.
5. Rerun the Deploy portfolio to GitHub Pages workflow. Submit a test message and confirm delivery in the recipient inbox.

The direct mailto option works independently. When online delivery is not configured, the website shows a disabled submit button and directs visitors to email.

The backend verifies Turnstile server-side, restricts browser origins, validates inputs, fixes sender and recipient, and sets the visitor as Reply-To. An in-memory global request limit (30/hour, 100/day) adds protection; it resets on restart and is not a durable quota. Render Free may sleep after inactivity, so the initial request can be slow. Monitor usage and delivery. Free service quotas and terms apply.

## Run locally

Install dependencies with pip install -r requirements.txt. Run python app.py for Flask or python build_static.py followed by python -m http.server 8000 --directory dist for a static preview. The local Flask form is disabled on Render; use the public Pages form with Turnstile.

## Tests

python -m unittest discover -s tests -v

Delivery and security verification are mocked; a real message must be checked after setup.

## Privacy

Only public project summaries are displayed. Contact messages are sent to Brevo, and Cloudflare verifies the security challenge. No API keys, private repository code or client data belong in public builds.
