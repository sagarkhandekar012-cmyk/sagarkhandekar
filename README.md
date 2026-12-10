# Sagar Khandekar — QA Portfolio

Python / Flask and Jinja static portfolio. The public site is hosted at https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/.

## Cloudflare Worker deployment (no Render)

1. Open the existing Worker named sagarkhandekar in Cloudflare Workers & Pages. Switch from Preview to Production. Use Edit code to deploy cloudflare/worker.js to Production, or connect this repository with root directory /, production branch main, and deploy command npx wrangler deploy --config wrangler.jsonc. A root Wrangler configuration explicitly selects cloudflare/worker.js rather than automatically detecting static assets. The Wrangler name matches the existing Worker and keep_vars preserves dashboard text variables.
2. In Production Settings > Variables and Secrets, add BREVO_API_KEY and TURNSTILE_SECRET as Secret values and BREVO_SENDER_EMAIL and BREVO_RECIPIENT_EMAIL as Text values. Preview values do not automatically become production values. Never share private keys or publish them in GitHub.
3. Verify https://sagarkhandekar.sagarkhandekar012.workers.dev/health returns {"status":"ok","contact_ready":true}. This confirms required settings exist, not actual email delivery.
4. The production contact endpoint (https://sagarkhandekar.sagarkhandekar012.workers.dev/api/contact) and public sitekey are already configured as defaults in the Pages workflow. The workflow logs Worker health for diagnostics. The browser displays field-level validation and combines the international calling code and national number before submitting directly on Send message after Turnstile. It reports the actual API result without a separate readiness check or Retry connection button. Direct email remains available.
5. After production is configured, reload the portfolio and verify real email delivery. The public website URL stays unchanged.

Turnstile is verified server-side, with fixed hostname and action; API credentials are only accessed through Worker secrets. The recipient is fixed. This Worker uses no paid bindings, and Cloudflare and Brevo free plan usage limits apply. Turnstile mitigates automated abuse, but there is no durable application-level daily quota. Monitor usage and configure additional rate limits if needed.

## Run locally

Install dependencies with pip install -r requirements.txt. Run python app.py for Flask or python build_static.py followed by python -m http.server 8000 --directory dist for a static preview. The live GitHub Pages contact form uses the Cloudflare Worker; Flask is retained for local development.

## Tests

python -m unittest discover -s tests -v

Delivery and security verification are mocked; a real message must be checked after setup.

## Privacy

Only public project summaries are displayed. Contact messages are sent to Brevo, and Cloudflare verifies the security challenge. No API keys, private repository code or client data belong in public builds.

## Public portfolio assets

The static build copies the uploaded public resume.pdf byte-for-byte to the published site. The same-origin download link suggests Sagar_Khandekar_Resume.pdf; Flask serves the exact file as an attachment. The external demo API practice card and collection download are excluded from the portfolio. The Pages workflow runs a local Chromium smoke test and records a WebM demo. The recording contains only the public portfolio and never sends an email. Theme preference is saved locally in the visitor's browser. The three excluded samples (bug report, test case table and bug hunt) are not added.

## Search engine optimization

The published homepage has a single canonical URL, a descriptive title and description, ProfilePage/Person structured data, Open Graph and Twitter metadata, and a sitemap. SEO regression tests check the actual static output. Submit https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/sitemap.xml in Google Search Console under the existing URL-prefix property and inspect the canonical homepage URL. The verification token/file are preserved. A project Pages site is served below the origin root; robots.txt would need to be served at https://sagarkhandekar012-cmyk.github.io/robots.txt, not inside this project, so no ineffective nested robots file is created. Search indexing and rankings are not guaranteed. Keep sitemap lastmod accurate to meaningful changes in content or metadata.
