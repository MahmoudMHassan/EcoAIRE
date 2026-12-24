"""Retrieve a design passage and two result passages using only a search plan and PDFs."""
import json
import math
import re
from collections import Counter
from pathlib import Path

from scripts.passages import location, pages_from_pdf, passage
from experiments.pilot.protocol import DATA, sha

HERE = Path(__file__).resolve().parent


def words(text):
    return set(re.findall(r"[a-z]+[0-9]*", text.lower()))


def windows(pages, width=12, stride=4):
    for page, lines in enumerate(pages, start=1):
        end = max(len(lines) - width, 0)
        for start in sorted({*range(0, end, stride), end}):
            part = lines[start:start + width]
            text = passage(part)
            if text:
                yield dict(location(page, start + 1, start + len(part), text), text=text)


def retrieve(pages, task):
    candidates = list(windows(pages))
    tokens = [words(row["text"]) for row in candidates]
    frequencies = Counter(word for terms in tokens for word in terms)
    weight = {word: math.log((len(tokens) + 1) / (count + 1)) + 1
              for word, count in frequencies.items()}
    chosen = {}
    for label, cue in (("C", "context"), ("A", "evidence"), ("B", "evidence")):
        query = words(task[cue])
        ranked = []
        for row, terms in zip(candidates, tokens):
            if not query.intersection(terms):
                continue
            if any(row["page"] == prev["page"] and
                   min(row["last"], prev["last"]) - max(row["first"], prev["first"]) + 1 > 4
                   for prev in chosen.values()):
                continue
            # Stable sum and input order also make tied ranks reproducible.
            score = sum(weight[w] for w in sorted(query & terms))
            if cue == "evidence" and re.search(r"\d\.\d|\bn\s*=|\b[pP]\s*[<=>]", row["text"]):
                score *= 1.5
            ranked.append((score, row))
        if ranked:
            chosen[label] = max(ranked, key=lambda pair: pair[0])[1]
    if not chosen:
        raise ValueError(f"No matching passages for {task['question']}")
    return chosen


def inputs(plan, manifest, raw):
    papers = {}
    for key, task in plan.items():
        paper, test = key.split("/")
        if not paper or not test or not all(task[field].strip() for field in ("question", "context", "evidence")):
            raise ValueError(f"Missing test or search cue in {key}")
        if paper not in papers:
            source = manifest[paper]
            path = raw / source["file"]
            if sha(path) != source["sha256"]:
                raise ValueError(f"{paper}: unexpected PDF edition")
            papers[paper] = pages_from_pdf(path)
        yield key, retrieve(papers[paper], task)


if __name__ == "__main__":
    plan = json.loads((HERE / "plan.json").read_text())
    manifest = json.loads((DATA / "manifest.json").read_text())
    for key, spans in inputs(plan, manifest, DATA / "raw"):
        print(key)
        for name, row in spans.items():
            print(f"{name} p{row['page']} L{row['first']}–{row['last']} {row['text']}")
