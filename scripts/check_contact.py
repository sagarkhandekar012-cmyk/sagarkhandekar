"""Enable the public form only when the production Worker reports readiness."""
import json
import os
from urllib.parse import urlsplit
from urllib.request import urlopen

endpoint = os.environ.get("PUBLIC_CONTACT_ENDPOINT", "").strip()
ready_endpoint = ""
try:
    url = urlsplit(endpoint)
    if (url.scheme == "https" and url.hostname and not url.username and not url.password
        and url.path == "/api/contact" and not url.query and not url.fragment):
        with urlopen(f"https://{url.netloc}/health", timeout=12) as response:
            result = json.load(response)
        if result.get("status") == "ok" and result.get("contact_ready") is True:
            ready_endpoint = endpoint
except (OSError, ValueError, TypeError, AttributeError):
    pass
print("Production contact API ready." if ready_endpoint else "Contact API not ready; direct email remains available.")
with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
    output.write(f"endpoint={ready_endpoint}\n")
