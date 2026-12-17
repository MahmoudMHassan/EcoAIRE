"""Prespecified exact comparison. Missing or invalid responses earn zero."""
import json
import re
from decimal import Decimal
from jsonschema import Draft202012Validator
from .protocol import read

VALIDATOR = Draft202012Validator(read("schema.json"))


def canonical(field, value):
    if field == "p" and isinstance(value,str):
        m = re.fullmatch(r"\s*([<>=])\s*(\d*\.\d+|\d+)\s*", value)
        if m:
            return m[1], Decimal(m[2])
    if field == "locator" and isinstance(value,str):
        return re.sub(r"[.\s]", "", value.lower().replace("figure", "fig"))
    return value


def evaluate(answer, gold):
    try:
        row = json.loads(answer["raw"])
        valid = answer["finish"] == "stop" and VALIDATOR.is_valid(row)
    except (ValueError,TypeError):
        row, valid = {}, False
    if not valid:
        row = {}
    results = {}
    for field, expected in gold.items():
        actual = row.get(field)
        correct = valid and canonical(field,actual) == canonical(field,expected)
        results[field] = (int(correct),1)
    missed = not valid or row.get("statistic") is None or row.get("value") is None
    def subset(absent):
        fields = [k for k,v in gold.items() if (v is None)==absent]
        return sum(results[k][0] for k in fields), len(fields)
    # A treatment claim on an observational study or a richness-only causal
    # claim in any paper exceeds the evidence. Abstaining is not overclaiming.
    causal = row.get("inference") == "richness_causes" or (
        row.get("inference") == "treatment" and gold["inference"]=="association")
    results.update(
        exact=(sum(v[0] for v in results.values()),len(gold)),
        complete=(sum(row.get(k) is not None for k,v in gold.items() if v is not None),subset(False)[1]),
        unavailable=subset(True), reported=subset(False),
        missed=(int(missed),1), unsupported=(int(causal),1), invalid=(int(not valid),1),
        all_correct=(int(all(v[0] for v in results.values())),1))
    return results, {k:dict(expected=v,actual=row.get(k),schema_flag=not valid)
                     for k,v in gold.items() if not results[k][0]}
