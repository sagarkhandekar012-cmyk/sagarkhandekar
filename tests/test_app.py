import unittest
from unittest.mock import patch, Mock
from app import app, limiter

class PortfolioTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
        limiter.reset()
        self.client = app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as session:
            self.csrf = session["csrf"]

    def payload(self, **changes):
        return dict({"csrf": self.csrf, "name": "Test Visitor", "phone": "+91 9876543210", "company": "Example Ltd", "email": "visitor@example.com",
                     "subject": "QA role", "message": "I would like to discuss a QA opportunity."}, **changes)

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Playwright MCP", response.data)
        self.assertIn(b"Direct email", response.data)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json, {"status": "ok"})

    def test_bad_csrf(self):
        response = self.client.post("/contact", data=self.payload(csrf="bad"), follow_redirects=True)
        self.assertIn(b"Session expired", response.data)

    def test_invalid_email(self):
        response = self.client.post("/contact", data=self.payload(email="invalid"), follow_redirects=True)
        self.assertIn(b"Please enter valid details", response.data)

    @patch("brevo_contact.requests.post")
    @patch.dict("os.environ", {"BREVO_API_KEY": "fake-test-key", "BREVO_SENDER_EMAIL": "sender@example.com", "BREVO_RECIPIENT_EMAIL": "owner@example.com", "RENDER": ""})
    def test_success(self, post):
        post.return_value = Mock(status_code=201)
        post.return_value.json.return_value = {"success": True}
        response = self.client.post("/contact", data=self.payload(), follow_redirects=True)
        self.assertIn(b"Your message has been submitted", response.data)
        post.assert_called_once()

    @patch("brevo_contact.requests.post")
    @patch.dict("os.environ", {"BREVO_API_KEY": "fake-test-key", "BREVO_SENDER_EMAIL": "sender@example.com", "BREVO_RECIPIENT_EMAIL": "owner@example.com", "RENDER": ""})
    def test_provider_failure(self, post):
        post.return_value = Mock(status_code=400)
        response = self.client.post("/contact", data=self.payload(), follow_redirects=True)
        self.assertIn(b"Message could not be submitted", response.data)

    @patch("brevo_contact.requests.post")
    def test_honeypot(self, post):
        self.client.post("/contact", data=self.payload(website="spam"))
        post.assert_not_called()

if __name__ == "__main__":
    unittest.main()
