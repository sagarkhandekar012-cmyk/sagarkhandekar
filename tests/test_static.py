import hashlib
import shutil
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from build_static import build

class PagesTests(unittest.TestCase):
    def test_replacing_resume_updates_download_and_version(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source"
            source.mkdir()
            shutil.copytree(root / "static", source / "static")
            for name in ("sitemap.xml", "google5a429d88a1f95873.html"):
                shutil.copyfile(root / name, source / name)
            with patch("build_static.ROOT", source):
                versions = []
                for resume in (b"%PDF-1.4\nfirst", b"%PDF-1.4\nreplacement"):
                    (source / "resume.pdf").write_bytes(resume)
                    out = build(Path(temp) / "output")
                    version = hashlib.sha256(resume).hexdigest()[:8]
                    versions.append(version)
                    self.assertEqual((out / "resume.pdf").read_bytes(), resume)
                    self.assertEqual((out / "index.html").read_text(encoding="utf-8").count(f'href="./resume.pdf?v={version}"'), 2)
                self.assertNotEqual(*versions)

    def test_static_build(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {
            "PUBLIC_EMAIL": "qa@example.com", "PUBLIC_CONTACT_ENDPOINT": "https://example.com/api/contact",
            "PUBLIC_TURNSTILE_SITEKEY": "public-test-key", "BREVO_API_KEY": "private-test-key"
        }):
            out = build(temp)
            html = (out / "index.html").read_text(encoding="utf-8")
            for expected in ("1 year", "1,450+", 'href="./static/style.css"', 'href="./static/portfolio.css"',
                             'href="./"', 'mailto:qa@example.com', 'action="https://example.com/api/contact"',
                             'data-sitekey="public-test-key"'):
                self.assertIn(expected, html)
            self.assertIn('<meta name="google-site-verification" content="rpaXVm001MbBVowg_bU04NYDe83bwlF2XAMeZyxvTzQ" />', html)
            self.assertEqual((out / "google5a429d88a1f95873.html").read_bytes(), b"google-site-verification: google5a429d88a1f95873.html")
            import re
            import json
            import xml.etree.ElementTree as ET
            seo = json.loads(re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S).group(1))
            self.assertEqual(seo["@type"], "ProfilePage")
            self.assertEqual(seo["mainEntity"]["@type"], "Person")
            self.assertEqual(seo["mainEntity"]["name"], "Sagar Rajaram Khandekar")
            self.assertEqual(seo["mainEntity"]["jobTitle"], "Software Tester")
            self.assertEqual(seo["mainEntity"]["homeLocation"]["name"], "Mumbai")
            self.assertEqual(seo["mainEntity"]["worksFor"]["name"], "WDI Pvt. Ltd.")
            self.assertEqual(seo["inLanguage"], "en")
            self.assertIn("QA Engineer", seo["name"])
            for term in ("Manual testing", "API testing", "Automation testing", "Playwright MCP", "Selenium WebDriver", "CI/CD"):
                self.assertIn(term, seo["mainEntity"]["knowsAbout"])
            self.assertIn("Open to QA opportunities · QA Engineer roles", html)
            self.assertIn("<span>QA Engineer</span>", html)
            self.assertIn('id="collaboration"', html)
            self.assertIn('href="https://abhishekrgoud.github.io/" target="_blank" rel="noopener noreferrer"', html)
            self.assertIn("Senior Laravel Developer", html)
            self.assertGreater(html.index('id="collaboration"'), html.index('id="contact"'))
            self.assertEqual(seo["url"], "https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/")
            self.assertIn('<meta name="robots" content="index, follow, max-image-preview:large">', html)
            self.assertIn('<title>Sagar Rajaram Khandekar | Software Tester &amp; QA Engineer, Mumbai</title>', html)
            self.assertEqual(ET.parse(out / "sitemap.xml").findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")[0].text, "https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/")
            labels = re.findall(r'<section[^>]*id="[^"]+"[^>]*>\s*<p class="eyebrow">(\d{2}) / ', html)
            self.assertEqual(labels, [f"{i:02d}" for i in range(1, 13)])
            self.assertNotIn("00 / INTERACTIVE QA LAB", html)
            self.assertNotIn('id="contact-health"', html)
            for value in ('id="theme-toggle"', 'id="qa-showcase"', 'id="qa-notes"', 'id="learning"', 'Open to QA opportunities', 'playwright-demo.webm'):
                self.assertIn(value, html)
            self.assertIn('download="Sagar_Khandekar_Resume.pdf"', html)
            expected = (Path(__file__).resolve().parents[1] / "resume.pdf").read_bytes()
            self.assertEqual(html.count(f'href="./resume.pdf?v={hashlib.sha256(expected).hexdigest()[:8]}"'), 2)
            self.assertEqual((out / "resume.pdf").read_bytes(), expected)
            self.assertFalse((out / "static" / "qa-practice.postman_collection.json").is_file())
            self.assertNotIn("Download collection", html)
            self.assertNotIn("jsonplaceholder.typicode.com", html)
            self.assertNotIn("Postman API practice collection", html)
            self.assertNotIn("guide.html", html)
            self.assertIn("Sagar Rajaram Khandekar<span>.</span></span></a>", html)
            self.assertIn('<svg class="profile-logo"', html)
            self.assertIn('id="qa-crystal"', html)
            self.assertIn('id="hero-interactive"', html)
            self.assertIn('id="hero-pointer-canvas"', html)
            self.assertIn('id="site-pointer-canvas"', html)
            self.assertIn('src="./static/site-pointer.js"', html)
            self.assertTrue((out / "static" / "site-pointer.js").is_file())
            self.assertEqual(html.count('class="hero-letter"'), 14)
            self.assertIn('src="./static/hero-pointer.js"', html)
            self.assertTrue((out / "static" / "hero-pointer.js").is_file())
            self.assertIn('id="crystal-motion"', html)
            self.assertEqual(html.count('class="tech-item"'), 8)
            self.assertEqual(html.count('class="marquee-group"'), 1)
            self.assertNotIn('class="marquee-toggle"', html)
            self.assertEqual(html.count('data-motion-scene="'), 12)
            for section in ("skills", "work", "automation", "experience", "about", "qa-lab", "qa-showcase", "qa-notes", "learning", "credentials", "contact", "collaboration"):
                self.assertIn('data-motion-scene="' + section + '"', html)
            self.assertNotIn('class="tech-symbol', html)
            for brand in ("playwright", "selenium", "postman", "java", "typescript", "githubactions", "jira", "k6"):
                self.assertIn('./static/brands/' + brand + '.svg', html)
                self.assertTrue((out / "static" / "brands" / (brand + ".svg")).is_file())
            self.assertNotIn('Move your pointer to explore', html)
            self.assertNotIn('Interactive 3D QA illustration · No client data', html)
            self.assertNotIn('class="crystal-bottom"', html)
            self.assertIn('src="./static/motion.js"', html)
            self.assertTrue((out / "static" / "motion.js").is_file())
            self.assertNotIn('<img class="profile-logo"', html)
            self.assertNotIn('src="/static/', html)
            self.assertTrue((out / "static" / "favicon.svg").is_file())
            self.assertIn('property="og:image" content="https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/static/social-preview.png"', html)
            self.assertIn('property="og:url" content="https://sagarkhandekar012-cmyk.github.io/sagarkhandekar/"', html)
            self.assertIn('name="twitter:card" content="summary_large_image"', html)
            preview = (out / "static" / "social-preview.png").read_bytes()
            self.assertEqual(preview[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual((int.from_bytes(preview[16:20], "big"), int.from_bytes(preview[20:24], "big")), (1200, 630))
            self.assertEqual(html.count('class="certificate-link"'), 3)
            for marker in ('class="tech-marquee"', 'class="panel visual-card bug-visual"', 'class="about-visual"', 'class="contact-visual"', 'class="featured-brand"', 'Open to Work — Preferred Locations', 'Navi Mumbai', 'Pune', 'Hyderabad', 'Bengaluru', 'Chennai', 'class="location-title"', 'class="nav-resume"'):
                self.assertIn(marker, html)
            self.assertEqual(html.count('class="panel project professional-card"'), 4)
            self.assertEqual(html.count('class="project-card-body repo-card-body"'), 8)
            self.assertEqual(html.count('class="repo-source"'), 8)
            self.assertIn('class="grid projects repository-grid"', html)
            self.assertNotIn("7 service modules", html)
            self.assertNotIn("<span>Service modules</span>", html)
            self.assertNotIn("Built with Python", html)
            self.assertIn("mail.google.com/mail/?view=cm&amp;fs=1&amp;to=qa%40example.com", html)
            self.assertIn('name="country_code"', html)
            self.assertIn('<select id="contact-country_code"', html)
            self.assertNotIn('<datalist id="country-codes"', html)
            self.assertIn('value="+91" data-region="IN" selected>India (+91)', html)
            self.assertGreaterEqual(html.count('data-region="'), 230)
            self.assertIn('data-region="US">United States (+1)', html)
            self.assertIn('data-region="GB">United Kingdom (+44)', html)
            self.assertEqual(html.count('class="field-error"'), 8)
            self.assertIn('src="./static/contact-validation.js"', html)
            self.assertIn('name="company"', html)
            self.assertIn('type="file" name="attachment"', html)
            self.assertIn('accept=".pdf,.doc,.docx"', html)
            self.assertIn('enctype="multipart/form-data"', html)
            self.assertIn('name="phone"', html)
            self.assertIn("I’d be grateful", html)
            self.assertNotIn('href="./static/enquiry.css"', html)
            self.assertNotIn('class="panel enquiry-panel"', html)
            self.assertIn('data-theme="light"', html)
            self.assertNotIn('id="contact-retry"', html)
            self.assertIn('src="./static/contact.js"', html)
            self.assertIn('id="contact-security"', html)
            self.assertIn('preload="none"', html)
            self.assertNotIn('<script src="https://challenges.cloudflare.com/', html)
            for name in ("hero-pointer.js", "site-pointer.js"):
                code = (out / "static" / name).read_text(encoding="utf-8")
                self.assertNotIn("MutationObserver", code)
                self.assertIn("portfolio-motion-change", code)
                self.assertIn("pageshow", code)
            self.assertIn("disabled>Send message", html)
            self.assertNotIn("private-test-key", html)
            self.assertNotIn('name="csrf"', html)
            self.assertNotIn('action="/contact"', html)
            self.assertTrue((out / "static" / "style.css").is_file())
            self.assertTrue((out / ".nojekyll").is_file())

    def test_unconfigured_form(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {"PUBLIC_CONTACT_ENDPOINT": "", "PUBLIC_TURNSTILE_SITEKEY": ""}):
            html = (build(temp) / "index.html").read_text(encoding="utf-8")
            self.assertIn("Online messaging is temporarily unavailable", html)
            self.assertIn("disabled>Send message", html)

    def test_http_endpoint_is_disabled(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {"PUBLIC_CONTACT_ENDPOINT": "http://example.com/api/contact", "PUBLIC_TURNSTILE_SITEKEY": "public-test-key"}):
            self.assertIn("disabled>Send message", (build(temp) / "index.html").read_text(encoding="utf-8"))
