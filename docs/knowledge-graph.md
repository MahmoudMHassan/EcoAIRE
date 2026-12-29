# Query the evidence graph

Open **Hypothesis graph → JSON-LD · 6 tests** to download the [complete graph](../data/processed/biotic-resistance.jsonld). This includes all six tests regardless of the three shown on screen. **Download data** still exports the original study records as JSON.

A reviewer can follow one test from a reconstructed prediction to a result, limitation and cited page. For example, Gu’s growth experiment supports a prediction about performance after stocking. The linked Leprieur result concerns established species across basins. The graph keeps those questions separate, even though both tests concern biotic resistance.

## Run a query

After installing the project requirements, run the [example SPARQL query](evidence.rq) from the repository root.

```bash
.venv/bin/python - <<'PY'
from pathlib import Path
from rdflib import Graph

graph = Graph().parse("data/processed/biotic-resistance.jsonld", format="json-ld")
for row in graph.query(Path("docs/evidence.rq").read_text()):
    print(row.name, row.outcome, row.verdict, row.limit, row.article, row.page, sep=" | ")
PY
```

The query returns six rows. Add `FILTER (?verdict = "Supports")` inside the WHERE block to isolate the two Gu tests. They measure different outcomes and do not establish that richness prevents introductions.

## Identifiers and interpretation

The inline context uses Schema.org for articles and dataset metadata and PROV-O for source links. The project vocabulary uses the namespace `https://mahmoudmhassan.github.io/EcoAIRE/data/processed/biotic-resistance.jsonld#`. The identifiers are independent of browser state and file location. A paper uses its DOI URL. Each reviewed test uses its record ID, such as `#growth`, with suffixes `-H`, `-O`, `-C` and `-E` for its four dimensions.

| Follow from a test | Interpretation |
|---|---|
| `hypothesis`, `prediction` | Shared hypothesis and the explorer’s reconstruction of the paper-specific prediction. |
| `measurement`, `context` | Predictor, outcome, study design, spatial setting and inference. |
| `evidence` | Finding, scoped verdict, reasoning, directness and limitation. |
| `evidence → result` | Reported or derived numerical summaries. The p-value strings preserve inequality signs and printed precision. |
| `evidence → primarySource → schema:url` | PDF page used for the highlighted excerpt. Each dimension also links to its supporting locations through `prov:wasDerivedFrom`. |
| `publication → workbookAssessment` | Expert annotation for the selected workbook row. The authors’ conclusion remains on the article. |

This is a project-specific graph. Import into another ontology requires mapping its terms. A graph edge represents a recorded relationship and does not imply causality. Temporary interface settings and model trials are outside the export.

`make build` generates the graph and the offline browser copy from the validated study records. `make check` checks for drift. `make test-science` parses the graph and executes the example query. `make test-browser` compares the downloaded bytes with the packaged graph.
