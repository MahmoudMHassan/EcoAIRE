"""Exercise the source downloader without contacting publishers."""
import hashlib
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError

from scripts.download_sources import download


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.raw = Path(self.enterContext(TemporaryDirectory())) / "raw"
        self.open = self.enterContext(patch("scripts.download_sources.urlopen"))
        self.errors = self.enterContext(redirect_stderr(io.StringIO()))
        self.enterContext(redirect_stdout(io.StringIO()))
        self.sources = {
            name: dict(file=name, url=f"https://example.org/{name}",
                       sha256=hashlib.sha256(name.encode()).hexdigest())
            for name in ("source.pdf", "book.xlsx")
        }

    def test_resume_after_manual_download(self):
        url = self.sources["source.pdf"]["url"]
        self.open.side_effect = [HTTPError(url, 403, "Forbidden", {}, None), io.BytesIO(b"book.xlsx")]
        self.assertEqual(download(self.raw, self.sources), 1)
        self.assertIn(url, self.errors.getvalue())
        self.assertEqual(list(self.raw.iterdir()), [self.raw / "book.xlsx"])
        (self.raw / "source.pdf").write_bytes(b"source.pdf")
        self.open.reset_mock()
        self.assertEqual(download(self.raw, self.sources), 0)
        self.open.assert_not_called()

    def test_reject_bad_response_and_preserve_existing_copy(self):
        self.raw.mkdir()
        existing = self.raw / "book.xlsx"
        existing.write_bytes(b"another edition")
        self.open.return_value = io.BytesIO(b"<html>not a PDF</html>")
        self.assertEqual(download(self.raw, self.sources), 1)
        self.assertEqual(self.errors.getvalue().count("SHA-256 mismatch"), 2)
        self.assertEqual(list(self.raw.iterdir()), [existing])
        self.assertEqual(existing.read_bytes(), b"another edition")
        self.open.assert_called_once()

    def test_reject_unsafe_destination(self):
        self.sources["source.pdf"]["file"] = "../outside.pdf"
        self.assertEqual(download(self.raw, {"pdf": self.sources["source.pdf"]}), 1)
        self.open.assert_not_called()
