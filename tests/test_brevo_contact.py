import unittest
from unittest.mock import Mock, patch
from app import app, limiter
from brevo_contact import ORIGIN, HOSTNAME

@patch.dict("os.environ", {"BREVO_API_KEY":"test-key", "BREVO_SENDER_EMAIL":"sender@example.com", "BREVO_RECIPIENT_EMAIL":"owner@example.com", "TURNSTILE_SECRET":"test-secret"})
class ContactTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        limiter.reset()
        self.client = app.test_client()
        self.data = {"name":"Recruiter", "company":"Example Ltd", "phone":"+91 9876543210", "email":"recruiter@example.com", "subject":"QA role", "message":"We would like to arrange an interview.", "token":"test-token", "website":""}

    def send(self, **changes):
        return self.client.post("/api/contact", json=dict(self.data, **changes), headers={"Origin":ORIGIN})

    @patch("brevo_contact.requests.post")
    def test_delivery(self, post):
        check = Mock(ok=True)
        check.json.return_value = {"success":True,"hostname":HOSTNAME,"action":"portfolio_contact"}
        post.side_effect = [check, Mock(status_code=201)]
        response = self.send()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], ORIGIN)
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["to"], [{"email":"owner@example.com"}])
        self.assertEqual(payload["replyTo"]["email"], "recruiter@example.com")
        self.assertIn("Company: Example Ltd", payload["textContent"])
        self.assertIn("Phone: +91 9876543210", payload["textContent"])

    @patch("brevo_contact.requests.post")
    def test_invalid_token(self, post):
        check = Mock(ok=True)
        check.json.return_value = {"success":False}
        post.return_value = check
        self.assertEqual(self.send().status_code, 400)
        post.assert_called_once()

    @patch("brevo_contact.requests.post")
    def test_invalid_fields(self, post):
        self.assertEqual(self.send(email="invalid").status_code, 400)
        post.assert_not_called()

    @patch("brevo_contact.requests.post")
    def test_wrong_origin(self, post):
        self.assertEqual(self.client.post("/api/contact", json=self.data).status_code, 403)
        post.assert_not_called()

    def test_preflight(self):
        response = self.client.options("/api/contact", headers={"Origin":ORIGIN})
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], ORIGIN)
