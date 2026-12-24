# From a question to a reviewable extraction

Can a local language model recover the result that belongs to a particular ecological question? On 21 December 2026 we tested one combined request against three dependent requests on the same passages. The explorer’s six tests were already known when we wrote the questions. This is a retrospective case study of guided extraction.

[Trial results](results.md) · [Raw responses](run.json) · [Questions and search cues](plan.json) · [Prompts and schemas](protocol.py) · [Scientific decisions](../../data/annotations/review.md)

## What the trial showed

The three calls recovered the requested statistic type in **6/6** cases and the value in **3/6**. The combined request recovered the type in **3/6** and the value in **1/6**. Verdict agreement went the other way, from **4/6** in one call to **1/6** in three. Neither strategy matched all nine fields on any test.

The combined Gu survey response reached the token limit and scored zero. That pair accounts for three of the five extra matches under staging. Across the other five pairs, agreement was 17/45 for one call and 19/45 for three. This is a sensitivity check. The primary table includes every case. The staged arm also consumed more prompt tokens. One run per condition on six related tests cannot establish a general advantage.

| Test | What failed | What the source review checked |
|---|---|---|
| Capers · lakes | Both gave a missing result. The staged description mentioned the correct statistic in its response description but left the value field empty. | Total richness across invaded lakes in Figure 2C, distinct from mean richness in 2B. |
| Capers · plots | The staged count was 60. The number appeared in the passage and passed the automatic transcription checks. | Sixty lakes were tested, 23 had significant correlations and 16 of those were negative. |
| Capers · density | Both found three. One chose Supports and the other Contradicts. The staged citation points to an abstract with the count and missed the designated caption. | Three of six invaders declined significantly. The remaining estimates were inconclusive. The consistent-decline question stays neutral. |
| Gu · growth | The single call returned catch-share R² = 0.798. The staged call returned 0.673 but classified a decline as contradicting a predicted decline. Both used grams. | The growth formula and Figure 6 establish g/g. The negative trend supports slower growth under these treatments. |
| Gu · survey | The staged call recovered 0.458, labelled the survey experimental and supplied grams. The passages lacked the kilogram definition. | Surveys are observations. Figure 5 reports mass in kilograms. Check that the selected result and its unit refer to the same analysis. |
| Leprieur · basins | The staged field held 0.400 even though its explanation distinguished the correlation from the p-value. | Read the row label, statistic column, sign, p-value and footnote together. The coefficient is −0.034. |

Retrieval covered the numerical result in every case. It missed the chosen passages for the density definition, catch unit and adjustment set. Even with the growth formula present, Qwen used the wrong unit. These observations explain why the application keeps the source review as the basis for interpretation. [Scored disagreements](results.md#by-test) · [Publication checks](../../data/annotations/review.md)

## What goes into the application

The [source readers](../../scripts/results.py) parse the selected analyses from the three checked PDF editions. The [build](../../scripts/build_dataset.py) combines their numbers with the [reviewed annotations](../../data/annotations/records.json). The paired trial reads the same papers on a separate path. Its only browser output is a [summary](../../data/methods.js) in **Methodology → From paper to plot**. Changing an experimental answer cannot change a scientific verdict.

The unit of comparison is a test within a publication. A question identifies the relationship to investigate. The analyst chooses the test boundary and checks any nearby alternatives. The model drafts these properties.

| Stage | H/O/C/E properties | Review before use |
|---|---|---|
| Scope | H prediction, O predictor and response, C sample and design, context citation | Compare the claim with the authors’ wording. Check which taxa, treatments, observations and scales enter the analysis. |
| Result | E statistic, signed value, statistic and response units, n, p, source excerpt | Check the hypothesis row, analytical sample, uncertainty, denominator, p-value operator and figure axes together. |
| Interpretation | E verdict and reason | Check direction independently of R². Apply the authors’ criterion and limit the inference to the design and outcome. |

### Connection to ORKG

Jennifer D’Souza describes extracting comparable properties, parsing model responses and using shared templates for curated comparisons. The separate PDF question-answering demonstration shows retrieval before generation. [Custom columns at 16:12](https://www.youtube.com/watch?v=rUsD0UBHS1U&t=972s) · [Prompt and parser at 19:44](https://www.youtube.com/watch?v=rUsD0UBHS1U&t=1184s) · [Templates at 31:38](https://www.youtube.com/watch?v=rUsD0UBHS1U&t=1898s) · [PDF demonstration at 38:09](https://www.youtube.com/watch?v=rUsD0UBHS1U&t=2289s)

ORKG ASK describes semantic retrieval across articles and property extraction with an LLM. Here we start with selected papers, rank passages within each PDF with lexical search and store local JSON. The app’s graph connects the shared prediction to each test. The mapping below is conceptual. The project uses a local schema and performs no ORKG import or publication. [Oelen, Jaradeh and Auer, §3.2](https://ceur-ws.org/Vol-3759/paper7.pdf#page=4) · [Hi Knowledge template catalogue, Table 1](https://www.hi-knowledge.org/tools/ORKG)

| Local field | Related template IDs | Detail retained locally |
|---|---|---|
| H | R602693, R593830 | General hypothesis, reconstructed question and expected direction |
| O | R593806 | Predictor, outcome, transformation, units and denominator |
| C | R593657, R593670, R593806 | Study system, habitat, scale, sampling and design |
| E | R646660 | Test-specific assessment with numerical evidence, uncertainty, rationale and source links |

## How to reproduce the trial

1. **Retrieve.** Use the [project setup](../../README.md#rebuild-and-test) and [original PDF editions](../../docs/validation.md#source-audit). Run `.venv/bin/python -m experiments.staged.retrieve` to see the actual input text. Poppler 24.02 reads page-local lines. The [retriever](retrieve.py) ranks 12-line windows at stride four plus the final window. It sums inverse-frequency weights for distinct matching terms. Statistical markers multiply the evidence score by 1.5. C uses the context query, then A and B use the evidence query. At most four lines may overlap an earlier selection. All three are available to every request.
2. **Generate.** Each condition uses the same field descriptions, question, excerpts, [Qwen weights and runtime](../pilot/model.json), temperature 0 and seed 42. Each call starts fresh with a 384-token cap. The single call returns all fields. In the staged arm, each complete, schema-valid draft becomes an explicitly unverified input to the next call. The starting arm alternates by question. The staged arm costs more inference and allows more total output.
3. **Parse.** Preserve raw replies, completion status, usage and request hashes. Reject incomplete or structurally invalid calls. Flag missing citations, questionable units, p-value formatting and numbers absent from the excerpts. A flag is a request to check the source. A valid number can come from the wrong row, and a count written in words can trigger a false alarm.
4. **Evaluate.** Run `make staged-score` without weights or PDFs. Run `make verify` with the four originals to reconstruct passages and all 24 requests, including earlier drafts. The check compares input hashes and replays scoring. Fresh generation may differ across machines.

To run inference again, use the [pilot environment and weights](../pilot/README.md#optional-fresh-local-run) from the project root and a new filename.

```sh
data/raw/pilot-env/bin/python -m experiments.staged.run --out data/raw/paired.json
.venv/bin/python -m experiments.staged.run --verify data/raw/paired.json
.venv/bin/python -m experiments.staged.score --run data/raw/paired.json
```

### Phi-3 Mini compatibility trial

We ran [Phi-3 Mini 4K Instruct](https://huggingface.co/microsoft/Phi-3-mini-4k-instruct) (3.8B, Q4_K_M) on Windows. Studio returned HTTP 400 during sampler initialization for both schema-constrained and JSON-object output. For the 24 scored calls the runner appended the JSON schema to the system instructions and validated the generated text afterwards. The passages, field definitions, temperature, seed and output budget stayed fixed. The changed decoding method limits comparisons with other models.

| Arm | Strict matches | Rejected calls | Token limit | Individually usable fields | Individual matches |
|---|---:|---:|---:|---:|---:|
| Single | 0/54 | 6/6 | 0 | 44/54 | 19/54 |
| Staged | 3/54 | 10/18 | 4 | 8/54 | 3/54 |

Under strict scoring a single type error invalidates a call. For instance, Phi returned a quoted sample count and a range where the lake analysis required one number. All six staged result calls failed validation, so the interpreter never received a valid numerical draft. The secondary diagnostic credits correctly typed individual properties in complete JSON objects. It never coerces strings or repairs truncated responses.

Replay the [archived responses](windows/phi3-3.8b-mini-4k-instruct-q4_K_M.json) and verify actual message hashes with the original PDFs via `~/.local/bin/unsloth-run .venv/bin/python -m experiments.staged.phi`. The [runner](phi.py) launches live inference only when the archive is absent.

### Comparing the same source corrections

A single request asks one model to return the entire record. The hybrid needs two Qwen requests and a Mistral request. Both hybrid runs therefore belong in the staged column. Python source checks add no model calls.

The [retrospective check](recheck.py) applies the same source rules to archived extraction fields while freezing each original verdict and explanation. No model is called again. Run `~/.local/bin/unsloth-run .venv/bin/python -m experiments.staged.recheck` with the original PDFs.

| Saved run | Raw matches | After identical corrections | Verdicts |
|---|---:|---:|---:|
| qwen3.8 single | 45/54 | 53/54 | 5/6 |
| qwen3.8 staged | 42/54 | 50/54 | 4/6 |
| Qwen2.5 and Mistral hybrid | 42/54 | 51/54 | 4/6 |

The source readers can replace seven of the nine fields per case, including all numerical targets and citations. Design and verdict account for the differences after correction. The hybrid matched five designs and four verdicts. The single qwen3.8 run matched six designs and five verdicts. The resulting scores describe a system that uses previously selected source lines. They cannot establish general model accuracy. The separate live validated hybrid also changed the interpretation prompt and improved the growth explanation, which the nine-field metric does not score.

### Source validation

[Before and after](validated.md) · [Raw replies and field changes](validated.json) · [Source checks](validated.py) · [Explanation audit](validation_report.py)

We repeated the hybrid trial with the same model digests, extraction prompts, retrieval and call budgets. The change came before interpretation. Each case uses a manually selected analysis and PDF intervals. The validator rereads those lines with the existing numerical readers, checks the passage fingerprint and reconciles the statistic, signed value, units, sample, p-value and excerpt ID. It keeps a valid citation when several retrieved excerpts cover the result. A missing result passage or changed extraction stops the run. The scientific verdict and scoring reference are withheld.

Mistral receives the original question, a focused source excerpt and the checked fields. We also changed the instructions to request the exact statistic, including F and p for regressions. We removed unrelated analyses and unchecked scope prose from this prompt. These changes were tested together. The rerun cannot identify which change fixed the growth explanation.

- **Capers.** The within-lake packet includes negative, positive and inconclusive counts. The density packet includes the number of species tested. Mistral still called both supportive. For plots it changed from Contradicts to Supports despite reporting 16 negative, seven positive and 37 inconclusive results. The reference asks for consistency. Qwen's experimental classification of the density survey also remains uncorrected because the numerical reader does not validate design.
- **Gu.** The growth formula on PDF page 4 gives g/g. The regression sample remains unknown. The mass definition on page 5 gives kg. The validator isolates the growth and mass regressions on page 6 and excludes catch share. The audit checks each untouched explanation for the selected R², F and p and flags numbers from competing regressions. We extended the parser after inspection to recognize “R² of” and “R² value of” alongside equals signs. This diagnostic covers those numeric claims, not all prose.
- **Leprieur.** The packet uses the resistance row, the analytical sample and the Bonferroni criterion. It retains the equality operator for p. For non-regression tasks the trial schema expects a null response-unit field.

The nine extra matches come from deterministic source corrections. Qwen repeated its earlier replies and verdict agreement stayed at four of six. The result measures reconstruction of known analyses using source-specific rules. It does not estimate accuracy on new publications.

Run `.venv/bin/python -m experiments.staged.validation_report` for offline scores. Use `make verify` with the source files to check every prompt and correction. For fresh inference with the [Windows setup](#repeat-on-windows-with-unsloth-studio), choose a new output directory.

```sh
~/.local/bin/unsloth-run .venv/bin/python -m experiments.staged.validated --run data/raw/validated-repeat
```

### Hybrid experiment

[Comparison](hybrid.md) · [Raw replies and flags](hybrid.json) · [Runner](hybrid.py)

**What changed.** The 12 Qwen replies matched the earlier requests and outputs exactly. Mistral supplied verdicts for the three cases where Qwen ran out of tokens. Two matched the reference (lakes and growth). The third (plots) did not. The other three verdicts stayed the same. Relative to staged Mistral, the hybrid gained seven matches across the 48 extraction fields and lost one verdict match on density. Each field has equal weight in the total, so the preferred pipeline depends on what the reader needs.

**Errors requiring source review**

- **Capers.** The interpreter confused the directions of the within-lake associations. Sixteen negative and seven positive results give mixed evidence across 60 lakes. On density, the hybrid interpreted declines for three species as support for consistent declines across six. Mistral alone judged this neutral.
- **Gu.** Qwen extracted growth R² = 0.673, but Mistral explained the verdict with the survey catch-share regression, R² = 0.798. The individual Mistral run made the same mistake. For survey mass the hybrid’s structured p-value was < 0.001 while the explanation correctly gave p = 0.004. Neither growth nor survey mass was measured in the grams returned by Qwen. The reference uses g/g and kilograms respectively.
- **Leprieur.** The adjusted coefficient and neutral verdict matched. The structured p-value omitted the required equality operator. The response-unit field contained an outcome description where this schema calls for null.

The verdict score does not detect a wrong statistic inside an explanation. A useful next test would require every numerical claim in the rationale to match the selected result or trigger review. The [scientific judgments](../../data/annotations/review.md) remain separate from this trial.

We selected Qwen2.5 7B for scope and numerical results and Mistral 7B Instruct v0.3 for interpretation after reviewing their individual performance on these cases. We batched the six scope calls, then six result calls, then six interpretations so that only one GPU model was needed at a time. Each call started a fresh conversation. The same [prompts and field schema](protocol.py) transferred valid earlier drafts to the next call. The interpreter saw the three original retrieved excerpts. The reference judgments and validation flags were withheld. No values were corrected between stages.

The closest comparison is staged Qwen alone. The eight scored fields preceding the verdict are supplied by Qwen. Only the verdict can change when extraction repeats exactly. Comparing against staged Mistral shows how different drafts affect a common interpreter. A single call has a smaller total token budget. Report incomplete calls alongside agreement and inspect the free-text reasoning separately.

Run `.venv/bin/python -m experiments.staged.hybrid_report` offline to rescore the archived calls. Add `--verify` with the original PDFs to reconstruct all requests. On the [configured Windows setup](#repeat-on-windows-with-unsloth-studio), run the following command from Linux with a fresh output directory. The private files allow recovery after a connection loss. Repeat an interrupted run with the same directory.

```sh
~/.local/bin/unsloth-run .venv/bin/python -m experiments.staged.hybrid --run data/raw/hybrid-repeat
```

### Four identified Q4_K_M checkpoints

[Results and archived calls](checkpoints.md) · [Manifest digests](checkpoints.json)

Staged Qwen2.5 7B matched all six numerical values. Its interpretation requests for Capers’ lakes, Capers’ plots and Gu’s growth hit the token limit. Two of the other three verdicts matched. Staged Mistral matched five verdicts but changed the sign of the lake correlation from +0.006 to −0.006 while retaining the neutral verdict. These errors support separate checks on signed values, completeness and judgments. No model matched all nine fields for any test.

The explicit Llama tag and the earlier latest tag shared the same digest in the live inventory. All 24 raw replies matched the earlier trial exactly. Count this as a repeat of the same model when comparing deployments.

The [Ollama inventory](checkpoints.json) identifies the four installed manifests by digest. Each model gets the same six tests and both prompt strategies. The 96 calls include 24 combined requests and 72 stage requests. Later prompts include each model’s own valid drafts. The common output budget is 384 tokens per call, so the staged arm has more total capacity.

On the configured Linux host, keep the Studio reverse tunnel open and run the following command from the project root.

```sh
~/.local/bin/unsloth-run .venv/bin/python -m experiments.staged.checkpoints
```

The [batch runner](checkpoints.py) checks installation and digest through `~/windows-inference/switch-model.py --list`, selects one model at a time and restores the original selection. If a tag is missing, the switcher accepts `--pull TAG --wait`. Check the resulting digest against the inventory before reuse. The runner skips verified archives and resumes matching checkpoints after interruptions. For a fresh replication use a separate checkout with the four generated archives and report moved aside and an empty Studio output directory.

Reconstruct the table offline with `.venv/bin/python -m experiments.staged.studio_report --pinned`. Add `--verify` to validate all request hashes against the original PDFs. The manifest digest identifies the Ollama package. It cannot establish equivalence to a separately distributed GGUF with the same model name. The CPU baseline also uses a different runtime.

### Repeat on Windows with Unsloth Studio

[Windows results and archived replies](windows.md) use the same questions, retrieved passages and score as the original trial. Replay them offline with `.venv/bin/python -m experiments.staged.studio_report`. No Windows connection, weights or API key are needed for replay.

Fresh inference uses two machine-specific helpers that are external to this repository. The switcher selects an installed Ollama model. The wrapper supplies authentication and the OpenAI-compatible base URL `http://127.0.0.1:18888/v1` through a reverse SSH tunnel. The [runner](studio.py) only sends requests to that loopback address.

```sh
~/.local/bin/unsloth-run python3 ~/windows-inference/switch-model.py llama3.2
~/.local/bin/unsloth-run .venv/bin/python -m experiments.staged.studio run llama32
~/.local/bin/unsloth-run .venv/bin/python -m experiments.staged.studio score llama32
```

For the other two runs use switcher name `qwen` with runner name `qwen`, then `qwen3.8` with `qwen38`. Run one model at a time. The runner checks the source passages against the original trial and saves responses under `data/raw/studio/<model>/`. Resume with the same command after interruption. For fresh replicates use a new `--out` directory. The private checkpoints need the PDFs for full prompt reconstruction. The [archive script](studio_report.py) verifies the returned model identifier and drops the Windows manifest path before publishing copies.

The endpoint received a strict JSON schema, temperature 0, seed 42 and 384 output tokens per call. Each model uses its own chat template. The installed tags are mutable. We could verify their names but could not establish exact weight revisions, quantization, context limits or GPU allocation. Treat this as a comparison of the available deployments. The separately versioned CPU Qwen2.5 experiment remains the historical baseline.

**What a correct count can hide.** Both qwen3.8 arms extracted 16 negative within-lake associations and returned Supports. The staged explanation focused on 16 of 23 significant associations. Our question asks about consistency across all 60 lakes. Seven significant associations went the other way and 37 were inconclusive. This is a difference in the scope of the judgment. For a future trial, ask the model to list the total tested, counts in each direction and the inconclusive count before judging consistency. [Source review](../../data/annotations/review.md#capers-et-al-2007)

**Which regression belongs to the question?** Staged Llama selected 0.798 for Gu’s mass question, the fit for the catch share. Staged qwen selected 0.673, the fit for growth in the experiment. Both extracted genuine numbers from the paper. Pairing every statistic with its response, denominator and design would expose these substitutions before interpretation.

### Reading the scores

The scorer compares nine fields with the [frozen pilot reference](../pilot/reference.json) and checks that the current application still yields that reference. It maps inference to design, splits the unit into statistic and response units and replaces the old page and locator fields with an excerpt check. R² is unitless. Only regression targets require a separate response unit in this trial. An actual JSON null can earn credit for unreported or inapplicable fields. The p-value comparison preserves operators and ignores whitespace and trailing decimal zeros.

The [target spans](targets.json) specify one focal numerical result and one additional measurement or context check per test. The latter is a diagnostic outside the nine-field score. A different valid passage can miss the designated span. The queries and checks reflect familiarity with these papers. We inspected retrieval before scoring. A matching verdict alone does not establish that the draft’s description or reasoning is sound.

## Review another publication

Use the same framework with a new study ID. The worksheet works without Qwen. It includes local text excerpts, so keep working files under the ignored `data/raw/` directory.

1. Save a text-based PDF as `data/raw/new.pdf`. Run `sha256sum data/raw/new.pdf`. In `data/raw/new-manifest.json` record the actual digest, citation and edition. The minimum structure is `{"new":{"file":"new.pdf","sha256":"REPLACE_WITH_DIGEST"}}`.
2. Read the aim and methods. Write one entry per test in `data/raw/new-plan.json`. Use a question with a specific comparison and two search cues. Exclude answer values, page numbers and verdicts. For example, a study comparing mussel establishment across streams might use the following plan.

```json
{
  "new/streams": {
    "question": "Do streams with greater native richness have fewer established non-native mussel species? Extract the rank correlation across streams.",
    "context": "survey streams sampling species establishment richness",
    "evidence": "Spearman correlation native non-native mussel species richness"
  }
}
```

3. Generate an independent review sheet in a fresh file. Fill H/O/C/E from the paper, adding page and table or figure identifiers to each `refs` list. Keep the authors’ conclusion, workbook label and your decision separate. Record unresolved ambiguities. If a necessary passage is missing, inspect the original and record any revised search as a new plan.

```sh
.venv/bin/python -m experiments.staged.worksheet --manifest data/raw/new-manifest.json --plan data/raw/new-plan.json --out data/raw/review.json
```

4. Optionally compare your completed review with both model drafts. Use a separate output file to preserve your annotation.

```sh
data/raw/pilot-env/bin/python -m experiments.staged.run --manifest data/raw/new-manifest.json --plan data/raw/new-plan.json --out data/raw/new-run.json
.venv/bin/python -m experiments.staged.worksheet --manifest data/raw/new-manifest.json --plan data/raw/new-plan.json --run data/raw/new-run.json --out data/raw/drafts.json
```

The schema covers Pearson and Spearman correlations, R², counts and percentages. A new statistic needs its own definition and validation. The scorer targets the six archived cases. Extending the publication set requires a reviewed reference, source adapters and app-specific checks. [Integration notes](../../docs/validation.md#reuse-on-another-paper)
