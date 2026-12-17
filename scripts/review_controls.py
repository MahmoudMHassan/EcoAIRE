"""Reviewed citation map for the six focal tests, maintained outside the app data."""
from .verify_statistics import expect

# PDF page order. Several passages can share a page.
PAGES = {
    "capers": (3135, ["prediction", "questions survey", "analysis counts plots",
                       "lakeResult", "lakeFigure", "densityTable discussion", "densityFigure"]),
    "gu": (None, ["", "theory", "focus sites", "catch growth", "analysis",
                  "surveyResults experimentResults", "ratio mass", "experiment", "conclusion"]),
    "leprieur": (404, ["prediction", "results", "discussion", "table", "databases", "model"]),
}
VISUAL = {
    "capers": {"lakeFigure": "Figure 2C", "densityTable": "Table 1B", "densityFigure": "Figure 3A–F"},
    "gu": {"ratio": "Figure 4", "mass": "Figure 5", "experiment": "Figure 6"},
    "leprieur": {"table": "Table 1"},
}
# Order matters because the first citation is displayed beside the claim.
CITATIONS = {
    "capers/lakes": ("questions prediction", "analysis survey lakeFigure", "counts survey lakeFigure",
                     "lakeFigure lakeResult discussion"),
    "capers/plots": ("prediction questions", "analysis survey", "survey counts", "plots counts discussion"),
    "capers/density": ("questions discussion", "analysis survey densityTable", "densityTable analysis",
                       "densityFigure densityTable discussion"),
    "gu/growth": ("focus theory", "growth analysis experimentResults", "growth experimentResults",
                  "experiment experimentResults growth conclusion"),
    "gu/survey": ("focus theory", "catch ratio mass", "sites catch surveyResults",
                  "ratio mass surveyResults conclusion"),
    "leprieur/basins": ("prediction results", "model table", "databases table model",
                         "table results discussion"),
}
PLOTS = {
    "capers/lakes": ("correlation", "lakes", "Pearson’s r", "Reported"),
    "capers/plots": ("counts", "lakes", "Within-lake correlations", "Reported and derived"),
    "capers/density": ("counts", "species", "Response to higher density", "Derived"),
    "gu/growth": ("growth", "g/g", "Mean relative growth (g/g)", "Reported"),
    "gu/survey": ("regressions", "surveys", "Variation explained (R²)", "Reported"),
    "leprieur/basins": ("correlation", "basins", "Spearman’s ρ", "Reported"),
}


def check_manifest(manifest):
    correction = manifest["leprieur"].get("correction", {})
    expect("Leprieur Dataset S1 correction", correction.get("doi"), "10.1371/journal.pbio.0060322")
    expect("Leprieur published article, supplement excluded", manifest["leprieur"]["doi"],
           "10.1371/journal.pbio.0060028")
    expect("source inventory (no supplement)", sorted(manifest), ["capers", "gu", "leprieur", "workbook"])


def check_sources(study):
    sid, sources = study["id"], study["sources"]
    first, pages = PAGES[sid]
    locations = {key: n for n, keys in enumerate(pages, 1) for key in keys.split()}
    expect(f"{sid} source IDs", sorted(sources), sorted(locations))
    expect(f"{sid} conclusion citation", study["conclusionSource"], "conclusion" if sid == "gu" else "discussion")
    for key, page in locations.items():
        src = sources[key]
        printed = f"p. {first+page-1}" if first else f"07p{page}"
        expect(f"{sid}/{key} locator", (src["page"], src["where"]), (page, printed))
        expect(f"{sid}/{key} visual review", src["visualReview"], key in VISUAL[sid])
        if key in VISUAL[sid]:
            expect(f"{sid}/{key} {printed} panel", src["label"], VISUAL[sid][key])


def check_record(key, test, sources):
    for field, refs in zip("HOCE", CITATIONS[key]):
        actual = test[field]["refs"]
        for ref in actual:
            if ref not in sources:
                raise ValueError(f"{key}/{field}: unknown source {ref}, expected {refs}")
        expected = refs.split()
        locator = sources[expected[0]]["where"]
        expect(f"{key}/{field} primary citations ({locator})", actual, expected)
    locator = sources[test["E"]["refs"][0]]["where"]
    primary = {"capers/lakes":"lakeFigure", "capers/plots":"plots", "capers/density":"densityTable",
               "gu/growth":"experimentResults", "gu/survey":"surveyResults", "leprieur/basins":"table"}[key]
    expect(f"{key}/E primary source", test["E"]["primarySource"], primary)
    if primary not in {"densityTable", "table"} and not sources[primary].get("excerpt"):
        raise ValueError(f"{key}/E missing excerpt for {primary}")
    expect(f"{key}/H direction", test["H"]["expectedDirection"], "Negative")
    expect(f"{key}/E reviewed verdict ({locator})", test["E"]["verdict"],
           "Supports" if key.startswith("gu/") else "Neutral")
    plot = test["E"]["plot"]
    for field, value in zip(("type", "unit", "label", "origin"), PLOTS[key]):
        expect(f"{key}/E.plot.{field} ({locator})", plot.get(field), value)
