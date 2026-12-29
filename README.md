# EcoAIRE Evidence Explorer

**Can native biodiversity help freshwater communities resist invasion?**

[Open the EcoAIRE Evidence Explorer on GitHub Pages](https://mahmoudmhassan.github.io/EcoAIRE/) to compare six tests across three papers. See how each study measured resistance, explore why the findings differ and trace each result to the published evidence.

[Walkthrough](#try-the-comparison) · [Methodology](#methodology) · [Trace a result](#trace-a-value) · [Publications](#publications) · [Reproduce](#run-and-reproduce) · [Extraction trials](experiments/README.md) · [AI disclosure](#ai-assistance)

![Study comparison showing native plants in lakes, a tilapia growth experiment and fish establishment in river basins](screenshots/comparison.png)

## Try the comparison

1. **Start with growth.** Open **Methodology** and select **Switch to Gu’s growth experiment**. Under **Reported treatment values**, mean relative growth falls from 1.98 to 0.38 g/g. Open the growth finding and select **Full excerpt**. Toggle **Highlights** to inspect the printed regression on 07p6. The page link opens the original PDF.
2. **Compare establishment.** Close the panel and open **Hypothesis graph**. Select Leprieur’s **Established species count**. Tilapia can grow more slowly and still establish. The two studies ask different biological questions.
3. **Change the definition.** In **Key differences**, switch from **Growth** to **Establishment**. Gu’s growth result falls outside the new question. Leprieur provides indirect evidence. Choose **Coexistence** to see two relevant but inconclusive Capers tests. Expand **Outside scope** to see why other tests are excluded. Open any test to check its sources without changing the comparison.
4. **Change the measurement.** Open **Key differences**. In Gu’s separate river survey example, increase the catch of other fish from 10 to 30 kg. Tilapia stays at 10 kg while its share falls from 50% to 25%. Select **Switch Gu to River survey**, then **See both survey regressions**.
5. **Change the scale.** In **Study comparison**, open Capers’ lake evidence. The sample selector starts with 63 invaded lakes. Compare them with 5,644 pooled plots. Then switch to **Within-lake survey** to see how the associations differ across 60 lakes. **Plant density** compares six invaders.

**Reuse the evidence.** In **Hypothesis graph**, choose **JSON-LD · 6 tests** to download the [knowledge graph](data/processed/biotic-resistance.jsonld). [Run an example query](docs/knowledge-graph.md) to trace verdicts to measurements, limitations and original PDF pages. **Download data** still provides the original JSON records.

Each verdict names the specific outcome and shows a limit on its interpretation. For example, Gu measured growth after tilapia were present. Whether they could establish a population remains a separate question.

On narrow screens, use **Compare by** in **Study comparison** to choose Hypothesis, Measures, Context or Evidence to inspect all three papers. Use Tab to move between controls, arrow keys to switch tabs, Enter to open a finding and Escape to return. Copy the address to share the selected view and tests.

<details open>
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

**Comparison.** Label changes in biological prediction as **meaning**, changes in how a fixed outcome is measured as **measurement**, and changes in scale, setting or design as **context**. Labels can overlap. The [definition check](docs/methodology.md#comparison-rules) changes which tests apply while preserving each verdict. Shared observations preclude treating the six tests as independent votes.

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

All three PDFs stay local in `data/raw/`. We could not confirm redistribution permission for the full set, so GitHub Actions uses the same archived evidence for every paper. After setup, download and verify the four originals, then replay the full audit with the archived model replies.

```sh
make download-sources && make verify
```

The downloader checks SHA-256 against the [manifest](data/manifest.json) and reuses matching files. If a publisher blocks automatic downloads, follow the [manual fallback](docs/validation.md#download-and-verify-the-originals) and rerun the command.

Once the originals are in place, the verification checks work offline. To use an existing Chrome installation, set `CHROME_PATH` to its executable. Run `make serve` for the local server. The app uses no API key.

| Goal | Command | Inputs |
|---|---|---|
| Run scientific regression tests | `make test-science` | Python and reviewed extracts |
| Replay [Gu’s figure consistency check](docs/gu-figures.md) | `make check-gu` | Python and transcribed marker positions |
| Run browser tests on the packaged site | `make test-browser` | Node.js, Playwright and Chromium or Chrome |
| Verify saved app data without changing files | `make check` | Reviewed extracts |
| Replay the paired extraction trial | `make staged-score` | Saved responses and reviewed records |
| Prepare a blank H/O/C/E review with retrieved passages | `.venv/bin/python -m experiments.staged.worksheet` | Three original PDFs |
| Rebuild JSON, JSON-LD and JavaScript after editing the evidence | `make build` | Reviewed extracts |
| Check reproducibility without changing files | `make verify` | [Four original files](docs/validation.md#source-audit) and saved outputs |
| [Regenerate highlighted source excerpts](docs/validation.md#publication-highlights) | `make passages` | Three verified PDFs and Poppler’s `pdftoppm` |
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
| [Assets](assets/) | Local illustrations, [cited PDF excerpts](assets/passages/) and the [DM Sans](assets/fonts/dm-sans-OFL.txt) and [STIX Two Text](assets/fonts/stix-two-text-OFL.txt) font licenses. |

### Validation

Local checks for dataset **1.3.1** passed the Python tests and the Chromium suite. The browser suite exercises all six study combinations and checks four views at 29 widths from 320 to 1,920 px. Full and offline builds produced byte-identical app data. These checks cover transcription, consistency and interface behavior. Independent scientific review remains pending. See the [validation protocol](docs/validation.md) for scope and limitations.

## AI assistance

OpenAI Codex (GPT-6) assisted with planning, workbook screening, paper selection, extraction, source checks, scientific interpretation, code, testing and documentation. OpenAI image generation supplied the landscape and study illustrations. We also [tested open-weight models](experiments/README.md) to see how reliably they could extract and interpret evidence from the three papers.

We reviewed and checked all AI-assisted outputs. For the scientific records, we checked reported values, units and citations against the papers and [documented disagreements](data/annotations/review.md). The explorer displays the reviewed records. Its scientific judgments remain open to domain expert reviews.
