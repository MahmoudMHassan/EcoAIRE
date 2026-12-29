# Checking the evidence

The application uses curated records. The pipeline rebuilds the display from these decisions. It cannot independently reproduce each paper’s analysis from raw observations.

## Public verification

The [repository and README](https://github.com/MahmoudMHassan/EcoAIRE) and the [live explorer](https://mahmoudmhassan.github.io/EcoAIRE/) opened without signing in. All four desktop screenshots appeared directly in the README. The walkthrough worked in Chromium at desktop and phone widths, including the highlighted excerpts, the change from growth to establishment and the catch example. The JSON-LD download contained all six tests.

The [validation workflow](../.github/workflows/validate.yml) checks the saved evidence, runs the scientific tests and exercises a staged copy of the site. The [Pages workflow](../.github/workflows/deploy.yml) publishes those tested files and repeats the browser checks against the public URL. Both workflows passed. Every hosted file matched its staged copy byte for byte.

To repeat the hosted check after [setup](../README.md#rebuild-and-test), run this command from the repository root with the same files as the published site.

```sh
SITE_URL=https://mahmoudmhassan.github.io/EcoAIRE/ make test-browser
```

The hosted check covers the explorer and its own assets. Publisher access can vary. The explorer includes the cited excerpts and page references so readers can inspect the evidence even when a publisher blocks a PDF request. The [scientific review](../data/annotations/review.md) describes how the judgments were made and where uncertainty remains.

## Source audit

We save the original editions locally so we can reproduce page references, numerical extraction and model prompts even if a publisher changes its download. We keep all three PDFs out of Git and the Pages site. [Leprieur et al.](https://doi.org/10.1371/journal.pbio.0060028) allow redistribution with attribution. We could not confirm equivalent permission for the [Capers article](https://esa.org/publications/our-policies/reusing-esa-journal-material/) or the [2014 Gu edition](https://doi.org/10.1051/kmae/2014018). Keeping the set together gives every paper the same verification process.

GitHub Actions checks archived data and responses for all six cases without downloading any papers. The Studio cache test uses passage fingerprints as stand-ins for text to test saving, resuming and rejecting a different model. Only the full audit reconstructs the original prompts and checks their hashes against the archived calls. A missing or mismatched source fails the full audit.

For dataset **1.3.1**, two builds from the original sources and an offline build from saved extracts produced identical app data. `make verify` repeats the comparison in temporary directories, checks the four extraction files and the JSON, JSON-LD and JavaScript outputs, and reconstructs the staged experiment’s passages and requests from the archived replies. `make reproduce` regenerates the extracts and app data from the originals.

### Download and verify the originals

Run `make download-sources` or `python3 -m scripts.download_sources` from the repository root with Python 3.12. The script uses the standard library and reads the URLs, filenames and SHA-256 hashes from the [manifest](../data/manifest.json). It saves verified downloads to `data/raw/`, checks existing files without network requests and exits unsuccessfully if any source fails. Verified files remain in place for the next run. GitHub Actions uses no live downloads for the source audit.

- **Publisher blocks automation.** Open the reported source URL in your browser. For example, if the [Gu PDF](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf) returns HTTP 403, try the [article page](https://doi.org/10.1051/kmae/2014018) and save the original PDF as `data/raw/gu.pdf`. Avoid printing to PDF, which changes the bytes.
- **Hash mismatch.** The script discards a mismatched download and leaves any existing local copy untouched. Move an incorrect local copy aside before retrying. If the publisher changed editions, obtain the recorded edition or review the source and page references before updating any hashes.
- **Resume.** Run `make download-sources && make verify` again. The first command must verify all four files before the second starts. This replays saved responses without running a model.

| Local file | Checks in `make reproduce` |
|---|---|
| `Hi-K_Biotic_resistance.xlsx` | Workbook identity, headers, 170 titled entries, habitat groups, duplicate outcomes and selected rows 28, 71 and 95. |
| `capers.pdf` | Sample definitions, within-lake directions, pooled and lake-level results, rounding, plot diameter and all six density coefficients with standard errors and p-values. |
| `gu.pdf` | Relative growth formula, five reported means and uncertainties, statistics and separate catch outcomes. |
| `leprieur.pdf` | Both native-richness rows in Table 1, including sign, p-value and analytical sample, plus the Bonferroni threshold. |

The full run checks short text anchors on 29 source locations, including figure captions. Text extraction can vary by Poppler version. Inspect mismatches against the PDF. Image axes and the scientific meaning of a passage require visual review. The [Leprieur correction](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0060322) applies to Dataset S1. We use the article’s unchanged Table 1.

### How a value enters the application

1. The source audit verifies the PDF edition, title, page anchors and reported statistics using Poppler’s layout mode. The [numerical readers](../scripts/results.py) separately use reading order (`pdftotext -raw`). Each reader takes a reviewed source ID and a line interval. Lines start at 1 on each PDF page. The [normalizer](../scripts/passages.py) expands ligatures and repairs the known statistical glyphs.
2. The [results file](../data/processed/results.json) records the source key, PDF page, inclusive line range, SHA-256 of the normalized passage and parsed values. The within-lake residual count and density counts are derived. For density the first p column belongs to the coefficient test. A second p column concerns the odds ratio.
3. Each `$result` in the [annotations](../data/annotations/records.json) addresses a value within that paper. For example, `basins.resistance.rho` selects `leprieur → basins → values → resistance → rho`. The builder resolves these references in plots and comparison rows. The [statistical controls](../scripts/verify_statistics.py) check the assembled values against separate transcriptions before the browser reads them.
4. The headings, hypotheses, variable definitions, scope, figure interpretations and judgments are editorial annotations. Read the [decision log](../data/annotations/review.md) alongside each test’s H/O/C/E source keys. A script can recover a negative coefficient. Deciding whether it addresses the proposed mechanism requires reading the design.

For a direct check, run this from the repository root. The final row and footnote on page 4 distinguish resistance from acceptance.

```sh
pdftotext -raw -f 4 -l 4 data/raw/leprieur.pdf - | sed -n '49,62p'
```

### Reuse on another paper

Start with the [local review worksheet](../experiments/staged/README.md#review-another-publication). Decide which results belong together, cite every H/O/C/E field and inspect the original table headings or figure axes. Have a second reader compare judgments and record unresolved disagreements. The search plan and draft schema accept new study IDs. The three-paper explorer has fixed inclusion checks, comparison text, charts and controls. Extending its dataset requires reviewed annotations, numerical readers for the new layout, new validation expectations and an update to those views.

## Offline checks

- `make check` validates the [screening record](../data/processed/screening.json) and rebuilds the JSON, JSON-LD and JavaScript outputs in a temporary directory. CI uses this check before the browser tests. A mismatch leaves the saved files untouched.
- The screening record stores SHA-256 hashes of the manifest, selection decisions, candidate CSV, extracted results and source locations. These detect drift since the last full audit. Anyone with write access could replace both the files and hashes. Use `make verify` with the original inputs to check the extraction itself.
- If an input changed, inspect the diff before regenerating. For a replacement PDF, compare its edition, corrections, first-page title, page numbering, table rows and figures before updating the manifest. Each cited phrase must occur exactly once on its specified page. Inspect missing or ambiguous matches visually. The source records retain short anchors, source notes and four short excerpts. The full audit checks each excerpt on its cited page with exact case and punctuation after normalizing whitespace and expanding the ﬁ ligature. The remaining two evidence panels display Table 1 entries from the checked numerical records.
- `make build` regenerates the JSON, JSON-LD and JavaScript from saved extracts and [reviewed annotations](../data/annotations/records.json). Raw-file verification is skipped in this mode.
- `make test` runs the [scientific tests](../tests/test_evidence.py) and [browser suite](../tests/test_application.spec.js). Each damaged fixture should fail for its stated reason. Checks include sign reversal, the wrong analytical sample, confusion between acceptance and resistance, incorrect units and unjustified causal labels.
- For Gu, the regression through the five rounded means yields R² ≈ 0.863. The authors report 0.673 for their original regression. The plot displays the authors’ statistic. The independent arithmetic check uses the two survey F statistics and residual degrees of freedom to verify the reported R² values.
- The browser suite opens a local file, then a project subpath. It checks all six test combinations, citations, accessible keyboard interactions, history, sample comparisons, the downloaded JSON and horizontal overflow at 29 widths. Failure traces are saved under `test-results/`.

## Reading the results

| Status | Meaning |
|---|---|
| Passed | The command completed successfully for the inputs and environment tested. |
| Failed | A mismatch or unexpected error stopped the check. Inspect the reported field, source or file before regenerating anything. |
| Skipped | The check did not run. Offline CI skips original PDFs and the workbook. The hosted check runs only after a manual deployment. |
| Manually reviewed | A reader inspected the source or interpretation. The [review log](../data/annotations/review.md) identifies the role of AI assistance and the limits of the review. |

### Scientific controls

Run `make test-science` for the [pipeline and statistical tests](../tests/test_evidence.py) and [citation tests](../tests/test_controls.py). The [reviewed citation map](../scripts/review_controls.py) is maintained separately from the generated collection. Each of the 24 fields is tested with a valid source key from the wrong passage. The seven tables and figures flagged for visual review must retain their identifiers and printed locations. The checks cannot read the axes or judge new claims. Review changes to sources or verdicts before updating the controls.

Reported values and inequality operators must match exactly. Only the derived diagnostics use rounding. The lake correlation rounds to two decimals for the caption. The fit to rounded growth means and the two R² checks from F use three decimals. The diagnostic fit does not replace the published regression.

### Gu’s survey figures

[Figure consistency check](gu-figures.md) documents the approximate coordinates, calibration, tolerance and the unresolved five-site comparison. Run `make check-gu` for the numerical summary. Both `make check` and `make verify` replay the marker checks. Only the latter also checks the source PDF. The Python controls bind each survey label to its source, direction, R² and p-value. Chromium checks the rendered rows against independent expectations and verifies the graph and evidence links.

### Browser and release checks

Run `make test-browser` for a staged copy of the [site files](../scripts/stage_site.js). Chromium compares each served file byte for byte with the staged copy and decodes the artwork. It checks all six combinations on desktop, opens their methodology traces and follows a model comparison to the reviewed evidence. For the final density and survey combination it checks all four views at each of the following widths in CSS pixels, with an 800 px viewport height.

```text
320 360 369 370 375 390 412 480 520 521 600 690 691 768 820
899 900 901 965 966 1024 1139 1140 1141 1280 1330 1331 1440 1920
```

The browser suite checks the visible verdict, scope and limitation for each test in the comparison, plots and graph. It also checks the announced scope after a selection change, the graph’s text layout and the mobile evidence row. The short explanations in `app.js` summarize the reviewed records. Review them alongside any changes to the scientific interpretation.

The graph check compares predictions, context, measurements, values and verdicts with the selected records. It verifies inline links, keyboard access, focus restoration and the shared text layout. At 320 px it opens a graph evidence panel, switches all four comparison dimensions and opens the species estimates. At 360 px it checks the illustrative catch-share calculation, the methodology shortcut, navigation from prediction to finding and reloading the selected evidence dimension. Browser failures after tracing starts save a screenshot, request diagnostics and a trace under `test-results/`. Inspect the trace with `pnpm exec playwright show-trace test-results/trace.zip`. The suite also checks the initial sample and displayed result for both Capers richness tests, keyboard navigation through the mobile choices, and the switch from the illustrative catch slider to the two survey regressions. The example preserves the slider value on that switch. Shared URLs store the selected study tests and view, while the illustrative slider resets on reload. Tests verify the alternative source labels and targets without requesting publisher websites.

## Offline experiment replay

`make staged-score` prints the [retrieval and extraction report](../experiments/staged/results.md). `make check` verifies that the saved run, plan, program versions, source identifiers and reference produce the archived report and the browser’s trial summary. With the PDFs, `make verify` also rebuilds the exact inputs of each call. To regenerate the report and `data/methods.js` from the archived run after editing their presentation, use `.venv/bin/python -m experiments.staged.score --write`.

`make pilot-score` prints the [paired report](../experiments/pilot/results.md). The scientific suite replays the archived responses with the frozen reference, verifies the full report and exercises deliberate scoring errors. No inference package, model download or API call is part of CI. [Pilot limitations](../experiments/pilot/README.md) apply separately from the evidence checks.

## Publication highlights

Each evidence panel includes a short, attributed excerpt of its primary source. The [region definitions](../scripts/source_highlights.py) specify each crop in PDF points from the top left. Poppler renders at 288 dpi. An independent SVG layer places the reviewer’s marks in a 144 dpi coordinate system over the untouched pixels. The default view groups portions of that crop under added labels, keeping each number in its original type. Select **Full excerpt** to verify column order and surrounding text or **Key values** to return. Switch off **Highlights** to hide the marks. On a narrow screen, scroll the full excerpt horizontally to inspect the entire line.

| Test | Check against the linked PDF |
|---|---|
| Capers, lake survey | Page 5, Figure 2C caption. Follow the line break to the rounded correlation for 63 lakes. |
| Capers, within lakes | Page 3, results. Check the significant count and both directions. |
| Capers, density | Page 6, Table 1B. Check the estimate, SE, t and first P column for each species. |
| Gu, growth | Page 6, Experiment 2. Check the direction and regression separately from the treatment comparison. |
| Gu, survey | Page 6, Experiment 1. Check both regressions in order, catch share then mass. |
| Leprieur | Page 4, Table 1. Check the resistance row and its coefficient and p-value. |

`make check` checks the saved PNG hashes, dimensions, page assignments and highlight bounds without network access. For an exact local comparison, run `.venv/bin/python -m scripts.source_highlights --compare` with the verified PDFs and the same Poppler build (26.05.0). Rasterization can vary across builds. Inspect differences before using `make passages` to replace the crops and [metadata](../data/passages.js). The checks cannot establish whether a marked passage supports an interpretation. Confirm each crop visually against the full page.
