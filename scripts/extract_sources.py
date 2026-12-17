"""Check versioned pages. An anchor match verifies location only."""
import hashlib
import subprocess
import unicodedata


def verify_files(raw, manifest):
    paths = {}
    for name, spec in manifest.items():
        path = raw / spec["file"]
        if not path.is_file():
            raise ValueError(f"Missing {path}. Obtain it from {spec['url']}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != spec["sha256"]:
            raise ValueError(f"{path.name}: SHA-256 mismatch. Expected {spec['sha256']}, "
                             f"found {digest}. Review edition and corrections.")
        paths[name] = path
    return paths


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).replace("ﬁ", "fi").split()).casefold()


def check_pages(study, pages):
    for name, src in study["sources"].items():
        page = src["page"]
        anchor = normalize(src["anchor"])
        matches = normalize(pages[page-1]).count(anchor) if anchor and 1 <= page <= len(pages) else 0
        if matches != 1:
            raise ValueError(f"{study['id']}/{name}: {matches} matches for {anchor!r} on PDF page {page}. "
                             "Inspect the page visually and supply a unique anchor.")
        if "excerpt" in src:
            # Preserve case and punctuation in displayed quotes. Expand the PDF fi ligature.
            text = " ".join(pages[page-1].replace("ﬁ", "fi").split())
            if text.count(src["excerpt"]) != 1:
                raise ValueError(f"{study['id']}/{name}: check quoted excerpt on PDF page {page}")


def extract(study, path):
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], encoding="utf8")
    pages = text.rstrip("\f").split("\f")
    if normalize(study["title"]) not in normalize(pages[0]):
        raise ValueError(f"{path.name}: expected article title on PDF page 1")
    check_pages(study, pages)
    verify_results(study["id"], pages)
    return len(pages)


def verify_results(sid, pages):
    """Match the printed statistics together, including the correct Table 1 row.

    These editions of the Capers and Leprieur PDFs encode '=' as ¼ and '<'
    as a comma. Preserve those less-than markers when matching the numeric checks.
    """
    required = {
        "capers": {
            2: ["circle with a 2 m diameter"],
            3: ["23 of the 60 lakes", "16 lakes", "seven lakes", "5644 samples, r = 0.19"],
            4: ["1654", "r = 0.02, P = 0.40", "63, r = 0.006, P = 0.96"],
            5: ["63 lakes, r = 0.01, P = 0.96"],
            6: ["Table 1. Results of logistic regression", "2980 sites where native plants occurred",
                "B) Density of native plants",
                "Cabomba caroliniana 0.0858 0.0628 1.3669 0.1716",
                "Glossostigma cleistanthum -0.3482 0.1165 -2.9891 0.0028",
                "Myriophyllum heterophyllum -0.1797 0.0520 -3.4542 0.0006",
                "Myriophyllum spicatum -0.0082 0.0413 -0.1985 0.8426",
                "Najas minor -0.4315 0.0972 -4.4417 ,0.0001",
                "Potamogeton crispus -0.0913 0.0946 -0.9650 0.3345"],
        },
        "gu": {
            4: ["(final g – initial g)/initial g"],
            5: ["51.50, 40.50, 72.48, 192.77 and 325.93",
                "28.93, 8.26, 2.21, 4.68 and 4.08"],
            6: ["59, 51, 48, 32 and 25", "R2 = 0.988) (Figure 3)",
                "55.14, P < 0.001, R2 = 0.798) (Figure 4)",
                "11.83, P = 0.004, R2 = 0.458) (Figure 5)",
                "1.98 ± 0.11, 1.02 ± 0.27, 0.89 ± 0.19, 0.64 ± 0.09 and 0.38 ± 0.05 grams",
                "25.56, P < 0.001", "39.02, P < 0.001, R2 = 0.673"],
            7: ["Figure 4 Relationship between species number and the weight ratio of Nile tilapia from 16 surveys",
                "Figure 5 Relationship between species richness and the total weight of Nile tilapia from 16 surveys"],
        },
        "leprieur": {
            4: ["Table 1. Spearman Rank Correlation", "(n = 597)",
                "Biotic acceptance hypothesis Number of native species 0.093 0.062",
                "Biotic resistance hypothesis Number of native species –0.034 0.400",
                "p , 0.006 (Bonferroni"],
        },
    }
    for number, fragments in required[sid].items():
        text = normalize(pages[number-1]).replace("¼", "=")
        if sid == "capers" and number == 6:
            # Poppler maps the minus glyph to STX in this edition.
            text = text.replace("\x02", "-").replace("−", "-")
        for fragment in fragments:
            if normalize(fragment) not in text:
                raise ValueError(f"{sid} PDF page {number}: missing published result {fragment!r}")
            if (sid, number) in {("capers", 6), ("leprieur", 4)}:
                # Require the table heading and its rows in published order.
                text = text.partition(normalize(fragment))[2]
