import base64
import unittest
from brevo_contact import validate_attachment, MAX_FILE

class AttachmentTests(unittest.TestCase):
    def test_optional(self):
        self.assertIsNone(validate_attachment(None))
    def test_pdf(self):
        data={"name":"JD.pdf","content":base64.b64encode(b"%PDF-1.4\nexample").decode()}
        self.assertEqual(validate_attachment(data), data)
    def test_invalid(self):
        for name, raw in [("JD.exe",b"%PDF-"),("JD.pdf",b"not PDF"),("../JD.pdf",b"%PDF-"),("JD.pdf",b"%PDF-"+b"x"*MAX_FILE)]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    validate_attachment({"name":name,"content":base64.b64encode(raw).decode()})
