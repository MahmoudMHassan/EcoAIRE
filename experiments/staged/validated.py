"""Source-check Qwen drafts before Mistral sees one analysis at a time."""
import argparse
import json
from pathlib import Path

from scripts.passages import pages_from_pdf, passage, location
from scripts.results import READERS
from .hybrid import (DATA, HERE, STAGES, configuration, digest, generate, inputs, load,
                     parse, request)

# Focal spans for the citation check, independent of the scoring labels.
# Additional intervals handle table headings, measurement definitions and context.
SOURCES = {
    "capers/lakes": ("whole", (4, 6, 9), []),
    "capers/plots": ("within", (3, 98, 100), [(3, 97, 101)]),
    "capers/density": ("density", (7, 31, 32), [(7, 31, 34)]),
    "gu/growth": ("growth", (6, 21, 23), [(4, 51, 52)]),
    "gu/survey": ("mass", (6, 14, 16), [(5, 19, 21)]),
    "leprieur/basins": ("basins", (4, 59, 59), [(4, 49, 50), (4, 60, 62)]),
}


def evidence(key, pages, chunks, draft):
    paper = key.split("/")[0]
    name, focal, extra = SOURCES[key]
    results = load(DATA / "processed/results.json")[paper][name]
    _, first, last, reader = READERS[paper][name]

    def text(interval):
        page, start, end = interval
        return passage(pages[page-1][start-1:end])

    block = text((results["page"], first, last))
    if location(results["page"], first, last, block)["sha256"] != results["sha256"]:
        raise ValueError(f"{key} source has drifted")
    v = reader(block)
    if v != results["values"]:
        raise ValueError(f"{key} numeric reader changed")
    page, start, end = focal
    citations = [k for k, s in chunks.items() if s["page"] == page and
                 s["first"] <= start and s["last"] >= end]
    if not citations:
        raise ValueError(f"{key} result not retrieved")
    cite = draft.get("evidence_source")
    if cite not in citations:
        cite = citations[0]
    checked = dict(n=v.get("n"), statistic_unit="unitless", response_unit=None,
                   evidence_source=cite, p=None)
    context = {}
    excerpt = text(focal)
    if name == "whole":
        checked.update(statistic="r", value=v["r"], p=v["comparisonP"])
        excerpt = excerpt.split("Fig. 2B). ")[-1]
    elif name == "within":
        checked.update(statistic="count", value=v["negative"], statistic_unit="lakes")
        context.update(positive=v["positive"], inconclusive=v["inconclusive"])
        excerpt = text(extra[0]).split(", demonstrating")[0]
    elif name == "density":
        checked.update(statistic="count", value=v["declines"], statistic_unit="species")
        context.update(total_species=len(v["coefficients"]), inconclusive=v["inconclusive"])
        excerpt = text(extra[0]).split("Native plant density in sampling")[0]
    elif name == "basins":
        checked.update(statistic="rho", value=v["resistance"]["rho"], p=v["resistance"]["comparisonP"])
        context["criterion"] = v["rule"]
        excerpt = " ".join((text(extra[0]), excerpt, text(extra[1])))
    else:
        definition = text(extra[0])
        if name == "growth":
            if "(final g – initial g)/initial g" not in definition:
                raise ValueError("Check growth definition")
            unit = "g/g"
            excerpt = excerpt.split("tively. ")[-1]
        else:
            if "kg" not in definition or "total catch" not in definition:
                raise ValueError("Check survey mass definition")
            unit = "kg"
        checked.update(statistic="R2", value=v["r2"], response_unit=unit, p=v["p"])
        context["F"] = v["f"]
    # Preserve checked fields, with an explicit audit trail for every repair.
    changes = {k: {"before": draft.get(k), "after": val} for k, val in checked.items()
               if k not in draft or draft[k] != val}
    return dict(result=checked, changes=changes, context=context, source=results["source"],
                focal=focal, additional=extra), excerpt


def interpretation(question, packet, excerpt):
    payload = request(question, {}, "interpretation", {})
    system, user = payload["messages"]
    system["content"] += (
        "\nUse only the selected analysis. Explain the direction and cite the exact selected "
        "statistic and value in one sentence. For a regression include R², F and p with its "
        "operator. Never infer a slope from R². For consistency questions consider every "
        "unit tested, including inconclusive results. Never invent a missing sample size.")
    facts = dict(packet["result"], **packet["context"])
    user["content"] = (f"Question: {question}\nSelected source: {excerpt}\n"
                       f"Checked evidence: {json.dumps(facts, ensure_ascii=False)}")
    return payload


def pipeline(call):
    plan = load(HERE / "plan.json")
    manifest = load(DATA / "manifest.json")
    spans = dict(inputs(plan, manifest, DATA / "raw"))
    pages = {p: pages_from_pdf(DATA / "raw" / manifest[p]["file"])
             for p in {key.split("/")[0] for key in plan}}
    cases = {k: {} for k in plan}
    drafts = {k: {} for k in plan}
    packets = {}
    for stage in STAGES:
        for i, key in enumerate(plan):
            question = plan[key]["question"]
            if stage == "interpretation":
                packet, excerpt = evidence(key, pages[key.split("/")[0]], spans[key], drafts[key])
                packets[key] = packet
                payload = interpretation(question, packet, excerpt)
            else:
                payload = request(question, spans[key], stage, drafts[key])
            reply = call(i, stage, payload)
            cases[key][stage] = dict(reply, prompt=digest(payload))
            parsed = parse(stage, reply)
            if parsed is None and stage != "interpretation":
                raise ValueError(f"Unusable extraction for {key} {stage}")
            drafts[key].update(parsed or {})
    return dict(config=configuration(), cases=cases, evidence=packets)


def verify(record):
    keys = list(load(HERE / "plan.json"))
    replay = pipeline(lambda i, stage, payload: record["cases"][keys[i]][stage])
    if json.loads(json.dumps(replay)) != record:
        raise ValueError("Validated inputs or evidence changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    args = parser.parse_args()
    if args.run:
        generate(args.run, pipeline, "validated.json")
    else:
        verify(load(HERE / "validated.json"))
