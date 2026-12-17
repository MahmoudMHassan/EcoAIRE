"""Frozen guided extraction protocol. No inference dependency for offline scoring."""
import hashlib
import json
import subprocess
from pathlib import Path
from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data"
CONDITIONS = ("zero", "one")


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def passages():
    manifest = json.loads((DATA/"manifest.json").read_text())
    papers = {}
    for key, task in read("tasks.json").items():
        sid = key.split("/")[0]
        if sid not in papers:
            src = manifest[sid]
            path = DATA/"raw"/src["file"]
            if sha(path) != src["sha256"]:
                raise ValueError(f"{sid}: unexpected source edition")
            raw = subprocess.check_output(["pdftotext","-raw",str(path),"-"], text=True)
            papers[sid] = raw.split("\n")
        lines = papers[sid]
        chunks = []
        for page, first, last in task["lines"]:
            selected = lines[first-1:last]
            if 1+sum(line.count("\f") for line in lines[:first]) != page or "\f" in "".join(selected[1:]):
                raise ValueError(f"{key}: PDF page mismatch")
            text = " ".join(" ".join(selected).split()).replace("ﬁ","fi").replace("ﬂ","fl")
            text = text.replace("¼","=").replace("\x02","-").replace("–0.","-0.").replace(" ,0."," <0.").replace("P , 0.","P < 0.").replace("p , 0.","p < 0.")
            chunks.append(f"[PDF page {page}] {text}")
        yield key, "\n".join(chunks)


def messages(key, passage, condition):
    history = [{"role":"system","content":(HERE/"instructions.txt").read_text()}]
    if condition == "one":
        demo = read("example.json")
        history += [{"role":"user","content":demo["passage"]+"\n"+demo["question"]},
                    {"role":"assistant","content":json.dumps(demo["answer"])}]
    return history + [{"role":"user","content":passage+"\n"+read("tasks.json")[key]["question"]}]


def reference():
    data = json.loads((DATA/"processed/studies.json").read_text())
    gold = {}
    for study in data["studies"]:
        for test in study["tests"]:
            tid = test["id"]
            e = test["E"]
            plot = e["plot"]
            n, p = plot.get("n"), None
            if tid in ("lakes","basins"):
                stat, value, unit, p = ("r" if tid=="lakes" else "rho"), plot["value"], "unitless", "="+plot["p"]
            elif tid in ("plots","density"):
                stat, value, unit = "count", plot["values"][0]["value"], plot["unit"]
                n = plot.get("sampleSize",sum(v["value"] for v in plot["values"]))
            elif tid == "growth":
                reg = plot["regression"]
                stat, value, unit, p = "R2",reg["r2"],plot["unit"],reg["p"]
            elif tid == "survey":
                mass = next(v for v in plot["values"] if v["source"]=="mass")
                stat, value, unit, p = "R2",mass["value"],"kg",mass["p"]
            else:
                raise ValueError(tid)
            ref, locator = {"lakes":("lakeResult","Fig 2C"), "plots":("plots",None),
                            "density":("densityFigure","Fig 3"), "growth":("experimentResults","Fig 6"),
                            "survey":("surveyResults","Fig 5"), "basins":("table","Table 1")}[tid]
            gold[study["id"]+"/"+tid] = dict(statistic=stat,value=value,unit=unit,n=n,p=p and p.replace(" ",""),
                page=study["sources"][ref]["page"],locator=locator,
                inference="treatment" if test["C"]["design"]=="Experimental" else "association", verdict=e["verdict"])
    if set(gold) != set(read("tasks.json")):
        raise ValueError("Reference and task IDs differ")
    return gold


def verify_freeze():
    lock = read("freeze.json")
    for name, expected in lock["files"].items():
        if sha(HERE/name) != expected:
            raise ValueError(f"{name} changed since freeze")
    return lock


def prepare():
    if (HERE/"freeze.json").exists():
        raise FileExistsError("Use a new pilot directory to change this protocol")
    expected = reference()
    validator = Draft202012Validator(read("schema.json"))
    for row in [*expected.values(), read("example.json")["answer"]]:
        validator.validate(row)
    dump(HERE/"reference.json", expected)
    files = ("protocol.py","metrics.py","infer.py","tasks.json","instructions.txt","model.json",
             "example.json","schema.json","requirements.txt","reference.json")
    dump(HERE/"freeze.json", dict(
        status="Exploratory. AI-assisted reference v1.3.0. No independent sign-off.",
        records=sha(DATA/"processed/studies.json"), manifest=sha(DATA/"manifest.json"),
        files={f:sha(HERE/f) for f in files},
        prompts={k:{c:digest(messages(k,text,c)) for c in CONDITIONS} for k,text in passages()}))


if __name__ == "__main__":
    prepare()
