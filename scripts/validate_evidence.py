from jsonschema import Draft202012Validator
from .review_controls import CITATIONS, check_record, check_sources
from .verify_statistics import expect, check_plots


def validate(data, schema):
    Draft202012Validator(schema).validate(data)
    selection = data["selection"]
    expect("titled rows", selection["titledRows"], 170)
    expect("AF freshwater", selection["freshwaterOnlyRows"],
           [7,14,15,28,56,63,71,73,94,95,115,144,158,160,170])
    expect("AF mixed", selection["mixedHabitatRows"], [24,86,87,99,166])
    expect("distinct publications", selection["distinctByTitleAndYear"],
           {"freshwaterOnly":14, "mixedHabitat":5})
    expected = {"capers":(28,"Questioned"), "gu":(71,"Supported"), "leprieur":(95,"Questioned")}
    expect("paper IDs", [s["id"] for s in data["studies"]], list(expected))
    plots = {}
    for study in data["studies"]:
        sid = study["id"]
        expert = study["expert"]
        expect(sid, (expert["row"], expert["stance"]), expected[sid])
        expect(sid+" predictor", expert["predictor"], "Number of native species")
        expect(sid+" outcome", expert["outcome"],
               "Biomass of exotic species" if sid == "gu" else "Number of exotic species")
        sources = study["sources"]
        expected_comparisons = {
            "capers": [(5644,.19,"< 0.0001","plots"), (1654,.02,"= 0.40","lakeResult"),
                       (63,.006,"= 0.96","lakeResult")],
            "leprieur": [(597,-.034,"= 0.400","table"), (597,.093,"= 0.062","table")]
        }
        expect(sid+" comparisons", [(r["n"], r["r"], r["p"], r["source"])
                                    for r in study.get("comparisons", [])],
               expected_comparisons.get(sid, []))
        check_sources(study)
        for t in study["tests"]:
            key = sid + "/" + t["id"]
            if key not in CITATIONS:
                raise ValueError(f"Unknown test ID {key}")
            if key in plots:
                raise ValueError(f"Duplicate {key}")
            exp = key == "gu/growth"
            expect(key+" design", (t["C"]["design"], t["C"]["inference"]),
                   ("Experimental","Treatment response") if exp else ("Observational","Association"))
            check_record(key, t, sources)
            plots[key] = t["E"]["plot"]
    expect("test IDs", list(plots), ["capers/lakes","capers/plots","capers/density",
                                    "gu/growth","gu/survey","leprieur/basins"])
    check_plots(plots)
