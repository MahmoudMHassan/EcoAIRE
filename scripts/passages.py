"""Page-local, one-based spans in Poppler's reading-order text."""
import hashlib
import re
import subprocess


def pages_from_pdf(path):
    raw = subprocess.check_output(["pdftotext", "-raw", str(path), "-"], encoding="utf-8")
    if not raw.strip():
        raise ValueError(f"{path}: no text layer, inspect the PDF before extracting")
    return [page.splitlines() for page in raw.rstrip("\f").split("\f")]


def passage(lines):
    text = " ".join(" ".join(lines).split())
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("¼", "=")
    text = text.replace("\x02", "-").replace("−", "-")
    # These editions encode some signs as an en dash or a comma. Keep
    # ranges (0.28–0.61) and ordinary list separators intact.
    text = re.sub(r"(?<!\d)–(?=0\.)", "-", text)
    text = re.sub(r"\b([Pp])\s*,\s*(?=0\.)", r"\1 < ", text)
    return re.sub(r" ,(?=0\.)", " <", text)


def location(page, first, last, text):
    return dict(page=page, first=first, last=last,
                sha256=hashlib.sha256(text.encode("utf-8")).hexdigest())
