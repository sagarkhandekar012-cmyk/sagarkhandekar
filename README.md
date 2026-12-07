# Sagar Khandekar — QA Portfolio

Python / Flask and Jinja static portfolio. The public site is hosted at https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/.

## Cloudflare Worker deployment (no Render)

1. In Cloudflare Workers & Pages, open or create a Worker named portfolio-contact. Do not replace an existing unrelated Worker. Deploy a starter Worker, then Edit code. Replace its code with the complete contents of cloudflare/worker.js and deploy.
2. In Worker Settings > Variables and Secrets, add BREVO_API_KEY and TURNSTILE_SECRET as Secret values. Add BREVO_SENDER_EMAIL and BREVO_RECIPIENT_EMAIL as Text values, using the verified sender and your inbox. Never share private keys or publish them in GitHub.
3. Copy the Worker HTTPS URL (workers.dev). Confirm /health returns {"status":"ok"}.
4. In GitHub repository Settings > Secrets and variables > Actions > Variables add PUBLIC_CONTACT_ENDPOINT = your Worker URL followed by /api/contact. PUBLIC_TURNSTILE_SITEKEY is already configured as a public default in the build.
5. Run Deploy portfolio to GitHub Pages and test actual contact form delivery. The public website URL stays unchanged.

Turnstile is verified server-side, with fixed hostname and action; API credentials are only accessed through Worker secrets. The recipient is fixed. This Worker uses no paid bindings, and Cloudflare and Brevo free plan usage limits apply. Turnstile mitigates automated abuse, but there is no durable application-level daily quota. Monitor usage and configure additional rate limits if needed.

## Run locally

Install dependencies with pip install -r requirements.txt. Run python app.py for Flask or python build_static.py followed by python -m http.server 8000 --directory dist for a static preview. The live GitHub Pages contact form uses the Cloudflare Worker; Flask is retained for local development.

## Tests

python -m unittest discover -s tests -v

Delivery and security verification are mocked; a real message must be checked after setup.

## Privacy

Only public project summaries are displayed. Contact messages are sent to Brevo, and Cloudflare verifies the security challenge. No API keys, private repository code or client data belong in public builds.
