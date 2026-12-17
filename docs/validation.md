# Checking the evidence

The application uses curated records. The pipeline rebuilds the display from these decisions. It cannot independently reproduce each paper’s analysis from raw observations.

## Source audit

Run `make verify` to compare two fresh full builds, an offline build from the first extraction and the saved outputs. It writes only to temporary folders. It checks all three extraction files and both app data files. Run `make reproduce` to regenerate the five files after reviewing changes.

Place the following four unmodified files in `data/raw/`. Follow the publisher links in the [manifest](../data/manifest.json) and save each download with its listed filename. If the journal rejects automated requests, download the PDF through a browser. The manifest records the edition by SHA-256. A changed hash requires checking the source and page locators before updating the record.

| Local file | Checks in `make reproduce` |
|---|---|
| `Hi-K_Biotic_resistance.xlsx` | Workbook identity, headers, 170 titled entries, habitat groups, duplicate outcomes and selected rows 28, 71 and 95. |
| `capers.pdf` | Sample definitions, within-lake directions, pooled and lake-level results, rounding, plot diameter and all six density coefficients with standard errors and p-values. |
| `gu.pdf` | Relative growth formula, five reported means and uncertainties, statistics and separate catch outcomes. |
| `leprieur.pdf` | Both native-richness rows in Table 1, including sign, p-value and analytical sample, plus the Bonferroni threshold. |

The full run checks short text anchors on 29 source locations, including figure captions. Text extraction can vary by Poppler version. Inspect mismatches against the PDF. Image axes and the scientific meaning of a passage require visual review. The [Leprieur correction](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0060322) applies to Dataset S1. We use the article’s unchanged Table 1.

## Offline checks

- `make check` validates the [screening record](../data/processed/screening.json) and rebuilds both app data files in a temporary directory. CI uses this check before the browser tests. A mismatch leaves the saved files untouched.
- The screening record stores SHA-256 hashes of the manifest, selection decisions, candidate CSV and source locations. These detect drift since the last full audit. Anyone with write access could replace both the files and hashes. Use `make verify` with the original inputs to check the extraction itself.
- If an input changed, inspect the diff before regenerating. For a replacement PDF, compare its edition, corrections, first-page title, page numbering, table rows and figures before updating the manifest. Each cited phrase must occur exactly once on its specified page. Inspect missing or ambiguous matches visually. The source records retain short anchors, source notes and four short excerpts. The full audit checks each excerpt on its cited page with exact case and punctuation after normalizing whitespace and expanding the ﬁ ligature. The remaining two evidence panels display Table 1 entries from the checked numerical records.

- `make build` regenerates the JSON and JavaScript from committed extracts and [reviewed annotations](../data/annotations/records.json). Raw-file verification is skipped in this mode.
- `make test` runs the [scientific tests](../tests/test_evidence.py) and [browser suite](../tests/test_application.spec.js). Each damaged fixture should fail for its stated reason. Checks include sign reversal, the wrong analytical sample, confusion between acceptance and resistance, incorrect units and unjustified causal labels.
- For Gu, the regression through the five rounded means yields R² ≈ 0.863. The authors report 0.673 for their original regression. The plot displays the authors’ statistic. The independent arithmetic check uses the two survey F statistics and residual degrees of freedom to verify the reported R² values.
- The browser suite opens a local file, then a project subpath. It checks all six test combinations, citations, accessible keyboard interactions, history, sample comparisons, the downloaded JSON and horizontal overflow at 29 widths. Failure traces are saved under `test-results/`.

## Reading the results

| Status | Meaning |
|---|---|
| Passed | The command completed successfully for the inputs and environment tested. |
| Failed | A mismatch or unexpected error stopped the check. Inspect the reported field, source or file before regenerating anything. |
| Skipped | The check did not run. Offline CI skips original PDFs and the workbook. The hosted check runs only after a manual deployment. |
| Manually reviewed | A reader inspected the source or interpretation. Record who performed the review, including AI assistance, in the [review log](../data/annotations/review.md). Independent review is pending. |

### Scientific controls

Run `make test-science` for the [pipeline and statistical tests](../tests/test_evidence.py) and [citation tests](../tests/test_controls.py). The [reviewed citation map](../scripts/review_controls.py) is maintained separately from the generated collection. Each of the 24 fields is tested with a valid source key from the wrong passage. The seven tables and figures flagged for visual review must retain their identifiers and printed locations. The checks cannot read the axes or judge new claims. Review changes to sources or verdicts before updating the controls.

Reported values and inequality operators must match exactly. Only the derived diagnostics use rounding. The lake correlation rounds to two decimals for the caption. The fit to rounded growth means and the two R² checks from F use three decimals. The diagnostic fit does not replace the published regression.

### Gu’s survey figures

[Figure consistency check](gu-figures.md) documents the approximate coordinates, calibration, tolerance and the unresolved five-site comparison. Run `make check-gu` for the numerical summary. Both `make check` and `make verify` replay the marker checks. Only the latter also checks the source PDF. The Python controls bind each survey label to its source, direction, R² and p-value. Chromium checks the rendered rows against independent expectations and verifies the graph and evidence links.

### Browser and release checks

Run `make test-browser` for a staged copy containing [12 allowed files](../scripts/stage_site.js). Chromium compares each served file byte for byte with the staged copy and decodes the artwork. It checks all six combinations on desktop. For the final density and survey combination it checks all four views at each of the following widths in CSS pixels, with an 800 px viewport height.

```text
320 360 369 370 375 390 412 480 520 521 600 690 691 768 820
899 900 901 965 966 1024 1139 1140 1141 1280 1330 1331 1440 1920
```

The browser suite checks the visible verdict, scope and limitation for each test in the comparison, plots and graph. It also checks the announced scope after a selection change, the graph’s text layout and the mobile evidence row. The short explanations in `app.js` summarize the reviewed records. Review them alongside any changes to the scientific interpretation.

The graph check compares predictions, context, measurements, values and verdicts with the selected records. It verifies inline links, keyboard access, focus restoration and the shared text layout. At 320 px it opens a graph evidence panel, switches all four comparison dimensions and opens the species estimates. At 360 px it checks the illustrative catch-share calculation, the methodology shortcut, navigation from prediction to finding and reloading the selected evidence dimension. Browser failures after tracing starts save a screenshot, request diagnostics and a trace under `test-results/`. Inspect the trace with `pnpm exec playwright show-trace test-results/trace.zip`. The suite also checks the initial sample and displayed result for both Capers richness tests, keyboard navigation through the mobile choices, and the switch from the illustrative catch slider to the two survey regressions. The example preserves the slider value on that switch. Shared URLs store the selected study tests and view, while the illustrative slider resets on reload. Tests verify the alternative source labels and targets without requesting publisher websites.

## Offline pilot replay

`make pilot-score` prints the [paired report](../experiments/pilot/results.md). The scientific suite replays the archived responses with the frozen reference, verifies the full report and exercises deliberate scoring errors. No inference package, model download or API call is part of CI. [Pilot limitations](../experiments/pilot/README.md) apply separately from the evidence checks.

## Release status

Local full-source and offline checks were exercised for data version 1.3.0. [Independent scientific review](../data/annotations/review.md) and signed-out public verification remain pending. A passing offline run says nothing about reachability of external publishers.

The [validation workflow](../.github/workflows/validate.yml) checks saved outputs and runs scientific tests before the browser job. The [manual Pages workflow](../.github/workflows/deploy.yml) on main deploys the exact directory that passed browser testing. A separate read-only job checks the published URL. A failed hosted check needs attention because deployment has already occurred. Record the release commit and the local `make verify` result separately. The [previous GitHub validation run](https://github.com/MahmoudMHassan/EcoAIRE/actions/runs/50107420611) passed at `321beab`. The updated candidate still needs its own remote validation and a hosted check. To restore a previous release, revert the problematic changes on main, validate the restored version and rerun the workflow.
