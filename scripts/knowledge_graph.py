"""Publish the reviewed tests as a self-contained, offline JSON-LD graph."""
from copy import deepcopy

FILENAME = "biotic-resistance.jsonld"
DOCUMENT = "https://mahmoudmhassan.github.io/EcoAIRE/data/processed/" + FILENAME
BASE = DOCUMENT + "#"
CONTEXT = {
    "@version": 1.1,
    "@vocab": BASE,
    "schema": "https://schema.org/",
    "prov": "http://www.w3.org/ns/prov#",
    "name": "schema:name",
    "description": "schema:description",
    "derivedFrom": "prov:wasDerivedFrom",
    "partOf": "schema:isPartOf",
    "url": "schema:url",
}
FIELDS = {"H": "Prediction", "O": "Measurement", "C": "Context", "E": "Evidence"}


def link(iri):
    return {"@id": iri}


def result_node(test_id, plot, source):
    """Preserve plotted values, including p operators and reported uncertainty."""
    result = deepcopy(plot)
    result["@type"] = "Result"
    result["@id"] = BASE + test_id + "-result"
    if "anova" in result:
        # RDF multi-values have no order. Keep numerator and denominator ordered.
        result["anova"]["df"] = {"@list": result["anova"]["df"]}
    for item in [result, *result.get("values", []), result.get("regression", {})]:
        for key in ("source", "meansSource"):
            if key in item:
                item[key] = source(item[key])
    return result


def knowledge_graph(data):
    hypothesis = BASE + "biotic-resistance"
    dataset = {
        "@id": DOCUMENT, "@type": "schema:Dataset",
        "name": "EcoAIRE · Freshwater biotic resistance",
        "schema:version": data["version"], "schema:about": link(hypothesis),
        "hasTest": [],
    }
    nodes = [dataset, {
        "@id": hypothesis, "@type": "Hypothesis", "name": data["hypothesis"],
        "description": data["canonical"], "question": data["prediction"],
        "derivedFrom": link(data["network"]),
    }]
    for study in data["studies"]:
        sid = study["id"]
        paper = "https://doi.org/" + study["doi"]

        def source(key):
            return link(BASE + sid + "-source-" + key)

        nodes.append({
            "@id": paper, "@type": "schema:ScholarlyArticle", "name": study["title"],
            "schema:creditText": study["authors"], "publicationYear": study["year"],
            "journal": study["journal"], "url": link(study["pdf"]),
            "authorConclusion": study["conclusion"], "conclusionSource": source(study["conclusionSource"]),
            "workbookAssessment": link(BASE + sid + "-workbook"),
        })
        nodes.append({
            "@id": BASE + sid + "-workbook", "@type": "WorkbookAssessment",
            "derivedFrom": link(data["workbook"]), "sheet": data["sheet"], **study["expert"],
        })
        for key, locator in study["sources"].items():
            nodes.append({
                **source(key), "@type": "SourceLocation", "partOf": link(paper),
                "url": link(f'{study["pdf"]}#page={locator["page"]}'),
                "page": locator["page"], "name": locator["label"], "printedLocation": locator["where"],
                "description": locator["note"],
                **({"schema:text": locator["excerpt"]} if "excerpt" in locator else {}),
            })

        for test in study["tests"]:
            tid = test["id"]
            identity = BASE + tid
            dataset["hasTest"].append(link(identity))
            record = {
                "@id": identity, "@type": "Test", "name": test["name"],
                "hypothesis": link(hypothesis), "publication": link(paper),
            }
            nodes.append(record)
            for key, kind in FIELDS.items():
                field = test[key]
                node_id = identity + "-" + key
                record[kind.lower()] = link(node_id)
                node = {
                    "@id": node_id, "@type": kind,
                    "derivedFrom": [source(ref) for ref in field["refs"]],
                    **{k: v for k, v in field.items() if k not in ("refs", "primarySource", "plot")},
                }
                if key == "O":
                    node["operationalizes"] = link(identity + "-H")
                if key == "E":
                    node["assesses"] = link(identity + "-H")
                    node["usesMeasurement"] = link(identity + "-O")
                    node["inContext"] = link(identity + "-C")
                    node["primarySource"] = source(field["primarySource"])
                    node["result"] = result_node(tid, field["plot"], source)
                    node["verdictDefinition"] = data["judgments"][field["verdict"]]
                nodes.append(node)
    return {"@context": CONTEXT, "@graph": nodes}
