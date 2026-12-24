"""Rescore raw and corrected fields. Audit unedited Gu explanations separately."""
import argparse
import json
import re
from decimal import Decimal

from .validated import HERE, DATA, STAGES, configuration, load, verify
from .score import compare, evaluate, counts

ARCHIVE = HERE / "validated.json"
GU = {"gu/growth": "growth", "gu/survey": "mass"}


def audit(reason, analysis, results):
    """Require the selected regression's complete numeric tuple, including p operator."""
    target = results[analysis]["values"]
    text = reason.replace("−", "-")
    number = r"([-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?)"
    issues = []
    for field, pattern in (("r2", r"\br\s*(?:²|\^?2|[- ]squared)"),
                           ("f", r"\bf(?:\s*\([^)]*\))?"), ("p", r"\bp(?:-value)?")):
        hits = re.findall(pattern + r"\s*(=|<|>|≤|≥|:|(?:value\s+)?of\b)\s*" + number, text, re.I)
        op, value = target["p"].split() if field == "p" else ("=", str(target[field]))
        if not hits:
            issues.append("missing " + field)
        elif any(("=" if sign == ":" or sign.lower().endswith("of") else sign) != op or Decimal(v) != Decimal(value)
                 for sign, v in hits):
            issues.append("wrong " + field)
    for name in ("growth", "mass", "share"):
        if name != analysis and any(
                Decimal(v) == Decimal(str(results[name]["values"][stat]))
                for v in re.findall(number, text) for stat in ("r2", "f")):
            issues.append("other regression: " + name)
    if re.search(r"\b(?:ratio of (?:Nile )?tilapia|catch share|weight ratio|catch proportion)\b", text, re.I):
        issues.append("check ratio wording")
    return issues


def evaluate_record(new):
    old = load(HERE / "hybrid.json")
    ref = compare(load(HERE / "run.json"))
    if new["config"] != configuration() or new["cases"].keys() != ref.keys() or new["evidence"].keys() != ref.keys():
        raise ValueError("Check settings and cases")
    rows = {}
    repeats = 0
    for key, target in ref.items():
        calls = new["cases"][key]
        previous = old["cases"][key]
        if calls.keys() != STAGES.keys():
            raise ValueError("Incomplete run")
        for stage in ("scope", "result"):
            repeats += all(calls[stage][k] == previous[stage][k] for k in ("prompt", "finish", "raw"))
        packet = new["evidence"][key]
        checked = dict(calls, result=dict(raw=json.dumps(packet["result"]), finish="stop"))
        row = rows[key] = dict(expected=target["expected"])
        for arm, source in [("Previous", previous), ("Raw", calls), ("Validated", checked)]:
            row[arm] = evaluate(source, target["expected"], target["citations"])
        original = json.loads(calls["result"]["raw"])
        if packet["changes"] != {k: {"before": original[k], "after": v}
                                 for k, v in packet["result"].items() if original[k] != v}:
            raise ValueError("Unexplained correction")
    return rows, repeats


def render(new):
    rows, repeats = evaluate_record(new)
    lines = ["# Does source validation prevent regression mix-ups?", "",
             f"We ran 18 new calls. {repeats}/12 Qwen extraction requests matched the earlier prompts, "
             "replies and stop reasons. Mistral received one selected analysis and checked evidence. "
             "The raw row pairs the original model fields from this rerun with Mistral’s new verdict. "
             "The validated row includes the Python corrections. These two rows describe the same calls.", "",
             "| Run | Fields | Non-null | Values | Units of response | n | p | Citations | Verdicts | All nine |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in ("Previous", "Raw", "Validated"):
        totals = counts(list(rows.values()), arm)
        fields = ["All fields", "Non-null fields", "value", "response_unit", "n", "p",
                  "evidence_source", "verdict", "All nine in one test"]
        lines.append("| " + arm + " | " + " | ".join(totals[f] for f in fields) + " |")
    lines += ["", "## Gu’s regression explanations", "",
              "Each check reads the untouched reason. A missing statistic, wrong operator or value, "
              "or number from a competing regression triggers review. This diagnostic is outside the nine-field score.", ""]
    results = load(DATA / "processed/results.json")["gu"]
    for name in ("growth", "mass", "share"):
        v = results[name]["values"]
        lines.append(f"- {name.capitalize()} · R² = {v['r2']}, F = {v['f']}, p {v['p']}")
    for key, name in GU.items():
        lines += ["", f"### {name.capitalize()}", ""]
        for arm in ("Previous", "Validated"):
            reason = rows[key][arm]["answer"].get("reason") or ""
            issues = audit(reason, name, results)
            status = ", ".join(issues) or "All three statistics match"
            lines += [f"**{arm}** · {status}", "", "> " + " ".join(reason.split()), ""]
    lines += ["## Corrections and remaining differences", "",
              "| Test | Verdict before → after | Reference | Python corrections | Remaining mismatches |",
              "|---|---|---|---|---|"]
    for key, row in rows.items():
        changes = new["evidence"][key]["changes"]
        repairs = [f"{k} {v['before']} → {v['after']}" for k, v in changes.items()]
        missed = [k for k, ok in row["Validated"]["matches"].items() if not ok]
        before, after = [row[a]["answer"].get("verdict") for a in ("Previous", "Validated")]
        lines.append(f"| {key} | {before} → {after} | {row['expected']['verdict']} | "
                     f"{', '.join(repairs) or '—'} | {', '.join(missed) or '—'} |")
    lines += ["", "The source rules and reference share previously reviewed analyses. The results describe "
              "these six known tests. No free-text explanation contributes to field agreement.", "",
              "[Methods](README.md#source-validation) · [Raw calls and corrections](validated.json) · [Previous run](hybrid.md)"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    record = load(ARCHIVE)
    if args.verify:
        verify(record)
    report = render(record)
    if args.check or args.verify:
        if report != (HERE / "validated.md").read_text(encoding="utf-8"):
            raise SystemExit("Validation report changed")
        print("Verified validation report" + (" and all requests." if args.verify else "."))
    else:
        print(report, end="")
