import unittest
from app import app

class RecruiterProfileTests(unittest.TestCase):
    def test_resume_highlights(self):
        app.config.update(TESTING=True)
        with app.test_client() as client:
            response = client.get("/")
            self.assertEqual(response.status_code, 200)
            for value in ["1 year", "300+", "December 2025", "AmozIT", "Kautilya Leadership Centre", "City Cards", "MINGLAR", "Playwright MCP", "TCS iON", "Direct email", "Send a message", "linkedin.com/in/sagar-khandekar-623m"]:
                with self.subTest(value=value):
                    self.assertIn(value.encode(), response.data)
            self.assertNotIn(b"github.com/sagarkhandekar012-cmyk/playwright_MCP", response.data)

if __name__ == "__main__":
    unittest.main()
