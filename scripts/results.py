"""Read the reported numbers for this edition. Interpretation stays in the annotations."""
import re

from .passages import location, pages_from_pdf, passage


def one(pattern, text):
    matches = list(re.finditer(pattern, text))
    if len(matches) != 1:
        raise ValueError(f"Expected one match for {pattern!r}, found {len(matches)}")
    return matches[0].groups()


def correlation(text):
    n, r, operator, p = one(r"n = (\d+)(?: samples)?, r = (-?\d+\.\d+), P ([<=]) (\d+\.\d+)", text)
    return dict(n=int(n), r=float(r), p=p, comparisonP=f"{operator} {p}")


def within_lakes(text):
    significant, total = one(r"significantly correlated in (\d+) of the (\d+) lakes", text)
    negative, = one(r"Correlation was negative in (\d+) lakes", text)
    positive, = one(r"Correlation was positive in (\w+) lakes", text)
    n, lower = int(total), int(negative)
    higher = 7 if positive == "seven" else int(positive)
    if lower + higher != int(significant) or int(significant) > n:
        raise ValueError("Within-lake directions do not sum to the reported total")
    return dict(n=n, negative=lower, positive=higher, inconclusive=n-lower-higher,
                calculation=f"{n} − {lower} − {higher}")


def density(text):
    n, = one(r"n = (\d+) sites where native plants occurred", text)
    body, = one(r"B\) Density of native plants (.+)", text)
    # Table 1B has two P columns. Read the one immediately following t.
    pattern = (r"([A-Z][a-z]+ [a-z]+) (-?\d+\.\d+) (\d+\.\d+) -?\d+\.\d+ "
               r"([<]?)(\d+\.\d+) [\d.]+ \d+ [\d.]+ [\d.]+")
    coefficients = []
    for species, estimate, se, operator, p in re.findall(pattern, body):
        coefficients.append(dict(species=species, estimate=float(estimate), se=float(se),
                                 p=f"{operator or '='} {p}"))
    if len(coefficients) != 6 or re.sub(pattern, "", body).strip():
        raise ValueError("Check all six Table 1B rows and column boundaries")
    significant = [row for row in coefficients if float(row["p"].split()[1]) < 0.05]
    if any(row["estimate"] >= 0 for row in significant):
        raise ValueError("Review the density summary for a significant increase")
    return dict(n=int(n), coefficients=coefficients, declines=len(significant),
                inconclusive=len(coefficients) - len(significant))


def regression(text):
    f, p, r2 = one(r"F = (\d+\.\d+), P ([<=] \d+\.\d+), R2 = (\d+\.\d+)", text)
    return dict(r2=float(r2), p=p, f=float(f))


def survey(text):
    n, = one(r"all (\d+) surveys", text)
    return dict(n=int(n), **regression(text))


def growth(text):
    df1, df2, f, p = one(r"F \((\d+), (\d+)\) = (\d+\.\d+), P ([<=] \d+\.\d+)", text)
    pairs = re.findall(r"(\d+\.\d+) ± (\d+\.\d+)", text)
    if len(pairs) != 5 or "one-, two-, three-, four- and five-species" not in text:
        raise ValueError("Check the order of the five growth means")
    means = [dict(species=i, mean=float(mean), plusMinus=float(error))
             for i, (mean, error) in enumerate(pairs, 1)]
    return dict(means=means, anova=dict(df=[int(df1), int(df2)], f=float(f), p=p), **regression(text))


def basins(text):
    n, = one(r"Hypotheses \(n = (\d+)\)", text)
    rule, = one(r"(p < \d+\.\d+) \(Bonferroni", text)
    values = dict(n=int(n), rule=rule)
    for label in ("resistance", "acceptance"):
        rho, p = one(rf"Biotic {label} hypothesis Number of native species (-?\d+\.\d+) (\d+\.\d+)", text)
        values[label] = dict(rho=float(rho), p=p, comparisonP=f"= {p}")
    return values


# Source ID in records.json, first and last line on its PDF page, reader.
# Select by analysis, including the two alternative samples and acceptance row.
READERS = {
    "capers": {
        "whole": ("lakeResult", 6, 9, correlation),
        "invadedPlots": ("lakeResult", 1, 4, correlation),
        "pooled": ("plots", 110, 112, correlation),
        "within": ("plots", 97, 101, within_lakes),
        "density": ("densityTable", 71, 93, density),
    },
    "gu": {
        "growth": ("experimentResults", 17, 23, growth),
        "share": ("surveyResults", 9, 13, survey),
        "mass": ("surveyResults", 14, 16, survey),
    },
    "leprieur": {"basins": ("table", 49, 62, basins)},
}


def extract_results(study, path):
    pages = pages_from_pdf(path)
    sid = study["id"]
    results = {}
    for name, (source, first, last, reader) in READERS[sid].items():
        page = study["sources"][source]["page"]
        lines = pages[page-1]
        if not 1 <= first <= last <= len(lines):
            raise ValueError(f"{sid}/{name}: span outside PDF page {page}")
        text = passage(lines[first-1:last])
        try:
            values = reader(text)
        except ValueError as error:
            raise ValueError(f"{sid}/{name}, PDF page {page}, lines {first}–{last}: {error}") from error
        results[name] = dict(source=source, **location(page, first, last, text), values=values)
    if sid == "gu" and results["share"]["values"]["n"] != results["mass"]["values"]["n"]:
        raise ValueError("Gu survey regressions have different sample sizes")
    return results


def resolve(item, results):
    """Fill explicit numerical slots within one study. Preserve annotated strings and labels."""
    if isinstance(item, list):
        return [resolve(child, results) for child in item]
    if not isinstance(item, dict):
        return item
    if "$result" in item:
        if len(item) != 1:
            raise ValueError("A result reference must occupy the entire field")
        name, *keys = item["$result"].split(".")
        value = results[name]["values"]
        for key in keys:
            value = value[key]
        return value
    return {key: resolve(child, results) for key, child in item.items()}
