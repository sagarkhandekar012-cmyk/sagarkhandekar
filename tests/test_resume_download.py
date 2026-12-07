import hashlib
import unittest
from app import app

class ResumeDownloadTests(unittest.TestCase):
    def test_exact_uploaded_resume_download(self):
        with app.test_client() as client:
            response = client.get("/resume.pdf")
            try:
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.mimetype, "application/pdf")
                self.assertIn("attachment", response.headers["Content-Disposition"])
                self.assertIn("Sagar_Khandekar_Resume.pdf", response.headers["Content-Disposition"])
                self.assertEqual(hashlib.sha256(response.data).hexdigest(), "67dd708064bcd1c3ff7d79acbedd9c98c86ca821cab84bcb6779bda5d75a212a")
            finally:
                response.close()
