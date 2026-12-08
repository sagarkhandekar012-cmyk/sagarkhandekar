from pathlib import Path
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
                self.assertEqual(response.data, (Path(__file__).resolve().parents[1] / "resume.pdf").read_bytes())
            finally:
                response.close()
