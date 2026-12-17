"""Preserve original Excel rows even when several outcomes share one title."""
import csv
import warnings
from openpyxl import load_workbook

HEADERS = {1: "Year", 2: "Title", 4: "Supported/Undecided/Questioned",
           5: "Number of native species/Other", 6: "susceptibility",
           31: "Terrestrial/Freshwater/Marine"}


def key(title, year):
    return " ".join(title.replace("’", "'").casefold().split()), int(year)


def screen(path, choices, out):
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unknown extension is not supported.*")
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            if "Relevant papers" not in book.sheetnames:
                raise ValueError("Missing sheet 'Relevant papers'")
            rows = list(book["Relevant papers"].values)
        finally:
            book.close()
    if not rows or "biotic resistance hypothesis" not in str(rows[0][0]).lower():
        raise ValueError("Expected the biotic resistance workbook")
    for i, header in HEADERS.items():
        if len(rows) < 3 or len(rows[2]) <= i or rows[2][i] != header:
            raise ValueError(f"Workbook row 3, column {i+1}: expected {header!r}")
    chosen = {key(x["title"], x["year"]): x["id"] for x in choices}
    if len(chosen) != len(choices) or len(set(chosen.values())) != len(choices):
        raise ValueError("Duplicate publication or ID in selection.json")
    matched = set()
    titled = []
    with out.open("w", newline="", encoding="utf8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow("row year title habitat group stance predictor outcome selection".split())
        for n, row in enumerate(rows[3:], 4):
            if not str(row[2] or "").strip():
                continue
            titled.append(n)
            habitat = " ".join(str(row[31]).casefold().split())
            tags = habitat.split(" and ")
            if set(tags) - {"marine", "terrestrial", "freshwater"}:
                raise ValueError(f"Unknown habitat at AF{n}: {habitat!r}")
            if "freshwater" not in tags:
                continue
            title, year = key(row[2], row[1])
            selection = chosen.get((title, year), "unreviewed")
            if selection != "unreviewed":
                if habitat != "freshwater" or selection in matched:
                    raise ValueError(f"Expected one freshwater-only row for {selection}, check row {n}")
                matched.add(selection)
            writer.writerow([n, year, row[2], habitat, f"{year} {title}", *row[4:7], selection])
    if titled != list(range(4, 174)):
        raise ValueError("Expected 170 titled rows at Excel rows 4–173")
    missing = set(chosen.values()) - matched
    if missing:
        raise ValueError(f"Unmatched selection IDs: {sorted(missing)}")
    return len(titled)


def summary(rows, count):
    pair = [r for r in rows if r["row"] in {"14", "15"}]
    if (len(pair) != 2 or pair[0]["group"] != pair[1]["group"]
            or {r["outcome"] for r in pair} != {"Establishment success", "Abundance of exotic species"}):
        raise ValueError("Expected distinct outcomes for one publication in rows 14 and 15")
    for r in rows:
        title, year = key(r["title"], r["year"])
        if r["group"] != f"{year} {title}":
            raise ValueError(f"Invalid publication group at row {r['row']}")
    only = [r for r in rows if r["habitat"] == "freshwater"]
    mixed = [r for r in rows if r["habitat"] != "freshwater"]
    return dict(habitatColumn="AF", titleColumn="C", yearColumn="B", rows="4–173",
                titledRows=count, freshwaterOnlyRows=[int(r["row"]) for r in only],
                mixedHabitatRows=[int(r["row"]) for r in mixed],
                distinctByTitleAndYear=dict(freshwaterOnly=len({r["group"] for r in only}),
                                            mixedHabitat=len({r["group"] for r in mixed})),
                expertColumns=dict(stance="E", predictor="F", outcome="G"),
                multipleOutcomes="Rows 14 and 15 describe separate outcomes for one paper.",
                rationale="Compare spatial scales, designs and stages of invasion.")
