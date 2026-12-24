# EcoAIRE Evidence Explorer

**Can native biodiversity help freshwater communities resist invasion?** Explore six tests across three papers. Compare what each study measured, see why the findings differ and trace a result to the original paper.

**GitHub Pages** · Publication pending at `https://mahmoudmhassan.github.io/EcoAIRE/`. For now, [run the app locally](#run-and-reproduce) by opening `index.html` after downloading the repository.

[Walkthrough](#try-the-comparison) · [Methodology](#methodology) · [Trace a result](#trace-a-value) · [Publications](#publications) · [Reproduce](#run-and-reproduce) · [Extraction trials](#extraction-trials) · [AI disclosure](#ai-assistance)

![Study comparison showing native plants in lakes, a tilapia growth experiment and fish establishment in river basins](screenshots/comparison.png)

## Try the comparison

1. **Start with growth.** Open **Methodology** and select **Switch to Gu’s growth experiment**. Under **Reported treatment values**, mean relative growth falls from 1.98 to 0.38 g/g. Follow the excerpt to 07p6 and the regression to Figure 6.
2. **Compare establishment.** Close the panel and open **Hypothesis graph**. Select Leprieur’s **Established species count**. Tilapia can grow more slowly and still establish. The two studies ask different biological questions.
3. **Change the measurement.** Open **Key differences**. In Gu’s separate river survey example, increase the catch of other fish from 10 to 30 kg. Tilapia stays at 10 kg while its share falls from 50% to 25%. Select **Switch Gu to River survey**, then **See both survey regressions**.
4. **Change the scale.** In **Study comparison**, open Capers’ lake evidence. The sample selector starts with 63 invaded lakes. Compare them with 5,644 pooled plots. Then switch to **Within-lake survey** to see how the associations differ across 60 lakes. **Plant density** compares six invaders.

Each verdict names the specific outcome and shows a limit on its interpretation. For example, Gu measured growth after tilapia were present. Whether they could establish a population remains a separate question.

On narrow screens, use **Compare by** in **Study comparison** to choose Hypothesis, Measures, Context or Evidence to inspect all three papers. Use Tab to move between controls, arrow keys to switch tabs, Enter to open a finding and Escape to return. Copy the address to share the selected view and tests.

<details>
<summary>Evidence panel and hypothesis graph screenshots</summary>

![Gu’s evidence panel showing the verdict rationale, limitations, original excerpt and reported growth means](screenshots/evidence-detail.png)

The graph links the shared hypothesis to each test. The dashed line marks a proposed mechanism. Circles identify observations and squares identify manipulated treatments. **Text view** presents one study at a time.

![Hypothesis graph showing how three predictions lead to different measurements and findings](screenshots/hypothesis-graph.png)

</details>

## Methodology

**Selection.** The [Hi Knowledge network](https://www.hi-knowledge.org/tools/hypothesis-networks) proposes that biodiversity can increase resistance to invasion. We chose [biotic resistance](https://v2020.hi-knowledge.org/invasion-biology/) because resistance can mean limiting establishment, coexistence or growth. In the [expert workbook](https://v2020.hi-knowledge.org/invasion-biology/excel/Hi-K_Biotic_resistance.xlsx), we screened 170 titled rows in *Relevant papers* by habitat (AF). Grouping by title and year gave 14 freshwater-only papers from 15 rows and five mixed-habitat papers. We selected three freshwater papers for contrasts in scale, measurement and design.

**Extraction.** We identified six tests with AI assistance. We split records when the predictor, outcome, spatial comparison or design changed. We marked all six predictions as reconstructions. The four fields below follow the screening framework and draw on the [ORKG ecology templates](https://www.hi-knowledge.org/tools/ORKG).

| Dimension | What the explorer records |
|---|---|
| H · Hypothesis | What should change if the prediction holds? |
| O · Operationalization | Which predictor, outcome, units and denominator express the prediction? |
| C · Context | Which organisms, design, spatial scale and sample enter the analysis? |
| E · Evidence | What estimate, uncertainty and source support the assessment? |

**Source to display.** Python parses numbers from selected PDF passages and table rows. We check units, denominators, directions and figure axes. The build inserts the [extracted values](data/processed/results.json) into the [annotations](data/annotations/records.json), checks the resulting records and packages them for the explorer. In **Methodology → From paper to plot**, expand a selected test to see the source, analysis choice, judgment and a separate extraction trial.

**Comparison.** Gu’s catch share and mass measure the same biomass question with different denominators. Growth and establishment concern different biological processes. Capers changes the spatial comparison from patches to lakes. The six tests share data, so we compare them individually and avoid pooling or counting votes.

**Interpretation.** Apply each paper’s statistical criteria. A clear result in the predicted direction **supports** the prediction. Clear reverse evidence **contradicts** it. Mixed or inconclusive evidence is **neutral**. We report the authors’ conclusion and workbook label alongside each judgment. Gu varied species identity with richness, limiting causal attribution.

[Extraction protocol](docs/methodology.md) · [Selection decisions](docs/selection.md) · [Scientific review log](data/annotations/review.md)

## Trace a value

Follow Leprieur’s basin comparison from workbook row 95 to **Neutral**.

1. **Define the test.** The prediction is fewer established invaders in basins with higher native fish richness. The authors adjust for six environmental and human factors. Of 1,055 mapped basins, 597 enter this analysis. [Methods, PDF p. 6](https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable#page=6)
2. **Read the right row.** The final resistance row gives **ρ = −0.034, p = 0.400**. The other native-richness row tests acceptance under different controls. The parser reads both and preserves the Bonferroni criterion. [Table 1, printed p. 407](https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable#page=4) · [PDF readers](scripts/results.py)
3. **Follow the number.** In the [extracted results](data/processed/results.json), follow `leprieur → basins → values → resistance → rho`. The [annotation](data/annotations/records.json) refers to it as `basins.resistance.rho`. Select **Download data** and inspect `E.plot.value` in the `basins` test. [Packaged records](data/processed/studies.json)
4. **Interpret the sign.** The direction fits the prediction, but p = 0.400 exceeds the 0.006 threshold. The test is inconclusive. The workbook’s **Questioned** label describes the paper. [Decision log](data/annotations/review.md#leprieur-et-al-2008)

## Publications

1. Capers, R. S., Selsky, R., Bugbee, G. J., & White, J. C. (2007). [Aquatic plant community invasibility and scale-dependent patterns in native and invasive species richness](https://doi.org/10.1890/06-1911.1). *Ecology, 88*(12), 3135–3143. [Within-lake results, p. 3137](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=3) · [Figure 2C](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=5) · [Table 1B](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=6) · [Figure 3](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=7) · [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/18229847/)
2. Gu, D. E., Luo, D., Xu, M., Ma, G. M., Mu, X. D., Luo, J. R., & Hu, Y. C. (2014). [Species diversity defends against the invasion of Nile tilapia (*Oreochromis niloticus*)](https://doi.org/10.1051/kmae/2014018). *Knowledge and Management of Aquatic Ecosystems, 414*, 07. [Methods, 07p4](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=4) · [Results, 07p6](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=6) · [Figures 4–5](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=7) · [Figure 6](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=8) · [FAO AGRIS record and abstract](https://agris.fao.org/search/en/providers/122436/records/67599e1bc7a957febdfe9068)
3. Leprieur, F., Beauchard, O., Blanchet, S., Oberdorff, T., & Brosse, S. (2008). [Fish invasions in the world’s river systems: When natural processes are blurred by human activities](https://doi.org/10.1371/journal.pbio.0060028). *PLoS Biology, 6*(2), e28. [Table 1, p. 407](https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable#page=4) · [Model, p. 409](https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable#page=6) · [PLOS full text](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0060028)

The **Sources** menu and each evidence panel include alternative links. PubMed and FAO AGRIS provide abstracts for context. Check numerical claims against the full paper. Use the printed page and figure or table number if the PDF opens at the beginning. The [source map](data/processed/source_locations.json) also contains page references and short evidence notes.

## Run and reproduce

Download or clone the repository and open `index.html` locally. Keep the folder structure intact. To serve the app instead, run `make serve` or the command below from the repository root and visit [the local server](http://127.0.0.1:8077/). Stop it with Ctrl+C.

```sh
python3 -m http.server 8077 --bind 127.0.0.1
```

The app, data and fonts work offline. Following external links requires internet access.

### Rebuild and test

For the optional pipeline use Python 3.12, Node.js 22 or 24, pnpm 10 or 11, and Make. Full PDF verification also requires Poppler’s `pdftotext` (tested with 24.02). From the repository root on Linux or macOS run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
pnpm install --frozen-lockfile
pnpm exec playwright install chromium
make check
make test
```

All three PDFs stay local in `data/raw/`. We could not confirm redistribution permission for the full set, so GitHub Actions uses the same archived evidence for every paper. For a full audit, obtain all three PDFs and the workbook using the [source instructions](docs/validation.md#source-audit) and run `make verify`.

These checks work offline after setup. To use an existing Chrome installation, set `CHROME_PATH` to its executable. Run `make serve` for the local server. The app uses no API key.

| Goal | Command | Inputs |
|---|---|---|
| Run scientific regression tests | `make test-science` | Python and reviewed extracts |
| Replay [Gu’s figure consistency check](docs/gu-figures.md) | `make check-gu` | Python and transcribed marker positions |
| Run browser tests on the packaged site | `make test-browser` | Node.js, Playwright and Chromium or Chrome |
| Verify saved app data without changing files | `make check` | Reviewed extracts |
| Replay the paired extraction trial | `make staged-score` | Saved responses and reviewed records |
| Prepare a blank H/O/C/E review with retrieved passages | `.venv/bin/python -m experiments.staged.worksheet` | Three original PDFs |
| Rebuild JSON and JavaScript after editing the evidence | `make build` | Reviewed extracts |
| Check reproducibility without changing files | `make verify` | [Four original files](docs/validation.md#source-audit) and saved outputs |
| Regenerate extracts and app data after reviewing source changes | `make reproduce` | Four original files |

`make verify` runs the full extraction twice, packages the first extraction offline and compares the results with the saved files byte for byte. It reconstructs the trial’s excerpts and prompts from the PDFs and saved drafts. Fresh inference is optional. [Reuse the workflow on a new paper](experiments/staged/README.md#review-another-publication)

### Project files

| Files | Purpose |
|---|---|
| [index.html](index.html), [app.js](app.js), [plots.js](plots.js), [styles.css](styles.css) | Static interface, shared selections, hypothesis graph, evidence panels and charts. |
| [Manifest](data/manifest.json), [candidates](data/processed/candidates.csv), [screening hashes](data/processed/screening.json) | Source editions, original workbook rows and provenance. |
| [Selection](data/annotations/selection.json), [records](data/annotations/records.json), [schema](schemas/hoce.schema.json) | Reviewed inputs and structural requirements. Edit these inputs before rebuilding. |
| [Build script](scripts/build_dataset.py), [JSON](data/processed/studies.json), [browser data](data/studies.js) | The build produces the same collection that the app exports as `biotic-resistance.json`. |
| [Passage readers](scripts/results.py), [numbers](data/processed/results.json), [trial summary](data/methods.js) | Source line ranges, values and separate model comparison shown in Methodology. |
| [Scientific and browser tests](tests/), [validation workflow](.github/workflows/validate.yml) | Offline checks on pushes and pull requests. The [Pages workflow](.github/workflows/deploy.yml) is manual. |
| [Assets](assets/) | Local illustrations and the [DM Sans](assets/fonts/dm-sans-OFL.txt) and [STIX Two Text](assets/fonts/stix-two-text-OFL.txt) font licenses. |

### Validation

Local checks for dataset **1.3.0** passed all 40 Python tests and the Chromium suite. The browser suite exercises all six study combinations and checks four views at 29 widths from 320 to 1,920 px. Full and offline builds produced byte-identical app data. These checks cover transcription, consistency and interface behavior. Independent scientific review remains pending. See the [validation protocol](docs/validation.md) for scope and limitations.

## Extraction trials

[Phi-3 Mini compatibility trial](experiments/staged/README.md#phi-3-mini-compatibility-trial) · [Same source corrections across models](experiments/staged/README.md#comparing-the-same-source-corrections)

**Source validation.** We repeated the Qwen and Mistral pipeline with analysis-specific PDF checks and a narrower interpretation prompt. Nine Python corrections raised field agreement from 42/54 to 51/54. Mistral reproduced both Gu regressions correctly in its explanations. Verdict agreement remained 4/6, with both disagreements in Capers. These checks use previously selected passages and do not establish performance on unseen papers. [Comparison and explanations](experiments/staged/validated.md) · [Validation method](experiments/staged/README.md#source-validation)

**Qwen extraction and Mistral interpretation.** In 18 fresh calls the hybrid matched 42/54 fields, compared with 40 for staged Qwen2.5 7B and 36 for staged Mistral 7B v0.3. All six numerical targets matched. Mistral alone matched five verdicts and the hybrid matched four. For Gu’s growth experiment the hybrid returned the expected verdict but cited a different regression in its explanation. [Comparison](experiments/staged/hybrid.md) · [Methods and error review](experiments/staged/README.md#hybrid-experiment)

**Four identified Windows checkpoints.** We ran 96 calls using Llama 3.2 3B, Mistral 7B Instruct v0.3 and Qwen2.5 Instruct at 1.5B and 7B, all Q4_K_M. Staged Qwen2.5 7B matched all six target values and 40/54 fields. Three interpretations reached the output limit. Staged Mistral matched five verdicts out of six. No record matched all nine fields. [Four-model comparison](experiments/staged/checkpoints.md) · [Reproduction steps](experiments/staged/README.md#four-identified-q4_k_m-checkpoints)

**Earlier Windows comparison.** Across 72 calls on three installed Unsloth Studio models, `qwen3.8:latest` with reasoning disabled recovered all six target values in both conditions. One call matched 45/54 fields and three stages matched 42/54. Both overinterpreted the 16 negative associations in Capers. The tasks were known in advance and the model tags may change. [Scores and replies](experiments/staged/windows.md) · [Setup and limitations](experiments/staged/README.md#repeat-on-windows-with-unsloth-studio)

**Staged extraction.** Keyword search found all six target results and three of six additional context passages. Qwen received the same excerpts in a single request and in three stages covering scope, results and interpretation. Staging raised field agreement from **17/54 to 22/54** but reduced verdict agreement from **4/6 to 1/6**. For Gu’s growth experiment it recovered R² = 0.673 and reversed the verdict. One single-call response hit the token limit. Neither strategy matched all nine fields for any test. [Results by test](experiments/staged/results.md) · [Protocol, error review and reuse](experiments/staged/README.md)

**Earlier prompting pilot.** With hand-selected passages, adding one example filled more expected fields (48/50 versus 40/50) but matched fewer fields overall (26/54 versus 30/54). The two trials use different questions, fields and inputs. Compare strategies within each trial. Run `make pilot-score` and `make staged-score` to replay them offline. [Pilot](experiments/pilot/README.md) · [Pilot results](experiments/pilot/results.md) · [Error review](experiments/pilot/review.md)

## AI assistance

OpenAI Codex (GPT-6) assisted with planning, workbook screening, paper selection, extraction, source checks, scientific interpretation, application code, testing and documentation. OpenAI image generation supplied the landscape and study illustrations. The original trials used local Qwen2.5-1.5B-Instruct. Windows trials used Llama 3.2, Mistral v0.3, Qwen2.5 and the installed qwen and qwen3.8 tags. Codex assisted with protocol design, scoring code and disagreement review. The app reads fixed data locally. Its scientific judgments come from the AI-assisted annotations and remain open to independent review.
