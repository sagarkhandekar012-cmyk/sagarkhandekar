"""Report production Worker readiness without disabling the static build."""
import json
import os
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

endpoint = os.environ.get("PUBLIC_CONTACT_ENDPOINT", "").strip()
try:
    url = urlsplit(endpoint)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.path != "/api/contact" or url.query or url.fragment:
        raise ValueError("Invalid endpoint configuration")
    request = Request(f"https://{url.netloc}/health", headers={"Origin": "https://sagarkhandekar012-cmyk.github.io", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=15) as response:
        result = json.load(response)
        print(f"Worker health HTTP {response.status}; status={result.get('status') == 'ok'}; contact_ready={result.get('contact_ready') is True}; CORS={response.headers.get('Access-Control-Allow-Origin') == 'https://sagarkhandekar012-cmyk.github.io'}")
        if result.get("contact_ready") is not True:
            print("Production Worker is missing required configuration or is running an older version.")
except HTTPError as exc:
    print(f"Worker health HTTP {exc.code}; check production deployment.")
    final_host = urlsplit(exc.geturl()).hostname or ""
    body = exc.read(8192).decode("utf-8", errors="replace").lower()
    print("Cloudflare Access/login detected:", "cloudflareaccess.com" in final_host or "cloudflare access" in body or "/cdn-cgi/access/" in exc.geturl())
    print("Cloudflare challenge detected:", exc.headers.get("cf-mitigated") == "challenge" or "just a moment" in body)
    print("Worker origin rejection detected:", "origin not allowed" in body)
    print("Response is JSON:", "application/json" in exc.headers.get("Content-Type", "").lower())
except (URLError, OSError, ValueError, TypeError, AttributeError) as exc:
    print(f"Worker health unavailable ({type(exc).__name__}); check production deployment.")
