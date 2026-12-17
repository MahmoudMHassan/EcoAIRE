"""Independent controls transcribed from the cited papers, not generated from the UI."""
from statistics import correlation

from .gu_figures import audit as audit_gu_figures


def expect(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected!r}, found {actual!r}")


def check_plots(plots):
    lake = plots["capers/lakes"]
    expect("capers/lakes E.plot r, p, n, source · p. 3138 and Figure 2C on p. 3139", (lake["value"], lake["p"], lake["n"], lake["source"]),
           (0.006, "0.96", 63, "lakeResult"))
    expect("Fig 2C rounding", round(lake["value"], 2), 0.01)
    within = plots["capers/plots"]
    expect("capers/plots E.plot.values · Capers p. 3137", [(x["label"], x["value"]) for x in within["values"]],
           [("Negative", 16), ("Inconclusive", 60-16-7), ("Positive", 7)])
    density = plots["capers/density"]
    rows = density["coefficients"]
    expect("capers/density E.plot.coefficients · Table 1B coefficients", [(r["species"], r["estimate"], r["se"], r["p"]) for r in rows], [
        ("Cabomba caroliniana", .0858, .0628, "= 0.1716"),
        ("Glossostigma cleistanthum", -.3482, .1165, "= 0.0028"),
        ("Myriophyllum heterophyllum", -.1797, .0520, "= 0.0006"),
        ("Myriophyllum spicatum", -.0082, .0413, "= 0.8426"),
        ("Najas minor", -.4315, .0972, "< 0.0001"),
        ("Potamogeton crispus", -.0913, .0946, "= 0.3345")])
    declines = sum(r["estimate"] < 0 and float(r["p"].split()[1]) < .05 for r in rows)
    expect("capers/density E.plot sample and counts · Capers Table 1B", (
        density["sampleSize"], [(x["label"], x["value"]) for x in density["values"]]),
        (2980, [("Lower occurrence", declines), ("Inconclusive", len(rows)-declines)]))
    growth = plots["gu/growth"]
    expect("gu/growth E.plot units, uncertainty, source · Gu 07p4 and Fig 6", (growth["unit"], growth["uncertaintyType"], growth["meansSource"]),
           ("g/g", "Unreported", "experimentResults"))
    points = growth["values"]
    expect("gu/growth E.plot.values · Gu 07p6", [(x["species"], x["mean"], x["plusMinus"]) for x in points],
           [(1,1.98,.11), (2,1.02,.27), (3,.89,.19), (4,.64,.09), (5,.38,.05)])
    means_fit = correlation(range(1,6), [x["mean"] for x in points])**2
    expect("diagnostic fit to rounded means", round(means_fit, 3), .863)
    expect("gu/growth E.plot.regression · Gu Fig 6 regression", growth["regression"],
           dict(r2=.673, f=39.02, p="< 0.001", population="Experimental observations", source="experiment"))
    expect("gu/growth E.plot.anova · Gu ANOVA 07p6", growth["anova"], dict(df=[4,16], f=25.56, p="< 0.001"))
    survey = plots["gu/survey"]
    expect("gu/survey E.plot.n · Gu survey count 07p6", survey["n"], 16)
    expect("gu/survey E.plot.values · Gu survey F 07p6", [v["f"] for v in survey["values"]], [55.14, 11.83])
    # Simple regression with an intercept, residual df = n - 2.
    expect("gu/survey E.plot.values · Gu Figures 4–5", [
        (x["source"], x["label"], x["direction"], x["value"], x["p"]) for x in survey["values"]],
           [("ratio", "Log catch share", "Negative", round(55.14/(55.14+14),3), "< 0.001"),
            ("mass", "Catch mass", "Negative", round(11.83/(11.83+14),3), "= 0.004")])
    audit_gu_figures()
    basin = plots["leprieur/basins"]
    expect("leprieur/basins E.plot.significanceRule · Leprieur Bonferroni Table 1", basin["significanceRule"], "p < 0.006")
    expect("leprieur/basins E.plot row, rho, p, n, source · Leprieur Table 1 final row", (basin["row"], basin["value"], basin["p"], basin["n"], basin["source"]),
           ("Biotic resistance hypothesis", -.034, "0.400", 597, "table"))
