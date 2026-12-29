# Scientific review of the six focal tests

## Scope clarification · dataset 1.3.1

Gu measured growth for two weeks after stocking across five richness levels and seven species combinations (07p4 and 07p6). Leprieur measured established species counts directly (Table 1). Those counts provide indirect evidence for establishment per introduction because the number of attempts is unknown. All six verdicts and numerical results remain unchanged. Independent review remains pending.

The [current records](../processed/studies.json) have SHA-256 `7cf00ca481f6f833aded3c2e17ff5881e03e83de5209223b670d1fb94826d9de`. The staged scorer verifies the original trial file against the frozen hash and compares the current evaluation fields with the original reference.

## Release review · dataset 1.3.0

**AI-assisted source and interpretation review complete · 17 December 2026. Independent scientific sign-off pending for all six tests.** OpenAI Codex rechecked the four fields of each record against the [source editions](../manifest.json). The original review covered version 1.2.0. The release review includes the evidence display and survey figure checks. All six judgments stand.

The [original trial dataset](../../experiments/pilot/studies-1.3.0.json) has SHA-256 `b3daefdeb7b51fbda83ebf424849e608d201f54e548d956fee5ee8b0642b9cf9`. This is also the dataset used by the frozen extraction pilot. Recheck affected records if the data, source editions or displayed interpretation change.

| Test | Judgment and scope | Main unresolved question |
|---|---|---|
| Capers · lakes | Neutral for richness among already invaded lakes | Does richness prevent first establishment? |
| Capers · plots | Neutral because significant directions vary among lakes | What explains the variation across lakes? |
| Capers · density | Neutral for a consistent decline across species, with support for three individual declines | Does richness itself matter at a given density? |
| Gu · growth | Supports lower two-week growth under the tested treatments | Can richness be separated from species identity and shared tanks? |
| Gu · catch | Supports an association with lower catches across 16 surveys | Would it persist after accounting for repeated sites? |
| Leprieur · basins | Neutral for the adjusted relationship with established species counts | What happens at a local introduction site? |

All six predictions are reconstructions. The workbook annotations refer to publications and their coded outcomes. The checks cover transcription, plotted direction, inference and consistency. No new observations were collected or individual-level models refitted.

## Capers et al. (2007)

**Lakes · Neutral · pp. 3135–3139, PDF 1–5.** The relevant prediction concerns coexistence in lakes with at least one invader. Figure 2C plots whole-lake species totals. Of 103 nonrandomly selected lakes, 60 yielded invaders in transects and three more in inventories. The text gives Pearson r = 0.006, p = 0.96 for 63 lakes. The caption rounds r to 0.01. The paper gives inconsistent values for the separate mean-richness comparison in panel B and the results text. Neither value enters our test. Habitat variation and selection on invasion limit interpretation.

**Plots · Neutral · pp. 3136–3138, PDF 2–4.** Use the specified 2 m diameter in place of rounded area. The authors excluded empty plots from correlations within each lake and applied Bonferroni adjustment. Among 60 lakes, significant r values were negative in 16 (−0.90 to −0.19) and positive in seven (0.28 to 0.61). The remaining 37 are derived by subtraction. Individual p-values are unavailable in this summary. The pooled comparisons of 5,644 plots and 1,654 plots with invaders answer different questions. Neither accounts for within-lake variation in the same way.

**Density · Neutral · pp. 3136–3137 and 3140–3141, PDF 2–3 and 6–7.** Native density is the maximum abundance rank among native species in each plot. Table 1B covers 2,980 plots with natives. Table 1A concerns presence. Use the first p column beside t for coefficient tests and retain the standard errors. For example, Glossostigma has p = 0.0028 there and 0.0031 in the second p column. The six estimates and their signs agree with the three declines marked in Figure 3B, C and E. Three inconclusive estimates do not establish zero effects. This partial pattern addresses density and cannot isolate a richness effect.

## Gu et al. (2014)

**Growth · Supports · 07p3–6 and 07p8–9, PDF 3–6 and 8–9.** All assemblages contained tilapia. One to five total species correspond to zero to four native companions. The two-week ratio and Figure 6 support g/g despite the results prose using grams. The ± type remains unspecified for the growth means. Figure 2 labels a separate catch measure. The omnibus ANOVA F(4, 16) = 25.56 tests group differences. Direction comes from the declining regression in Figure 6 (F = 39.02, R² = 0.673). Both report p < 0.001.

Seven combinations with three reported replicates imply 21 nominal observations, consistent with the ANOVA degrees of freedom. The methods describe seven tanks with three compartments each and averaging by mesocosm. The allocation and dependence of replicates remain unclear. Do not treat 21 as the number of independent tanks. Species identity also changes. Support applies to growth under these treatments.

**Survey · Supports · 07p3–7 and 07p9, PDF 3–7 and 9.** The 16 two-day surveys include repeated visits to five sites. Keep the two regressions together. Figure 4 uses the natural log of tilapia mass divided by all fish mass (R² = 0.798, p < 0.001). Figure 5 uses kilograms of tilapia (R² = 0.458, p = 0.004). Both slopes descend. R² alone has no sign. Hybrids count as tilapia. The five-site Figure 3 is a different aggregation. Native-only filtering and adjustment for repeated sites are unclear. Catch is a proxy for biomass.

**Figure consistency check · 17 December 2026.** The [AI-assisted marker check](../../docs/gu-figures.md) recovers both survey trends within 0.001 of reported R². Figure 3 concerns five sites. Its plotted slope differs in sign from a calculation using ratios of the printed mean catches. The aggregation remains unresolved. We exclude that comparison from the verdict and retain the original survey findings. Independent review remains pending.

## Leprieur et al. (2008)

**Basins · Neutral · pp. 404–409, PDF 1–6.** The paper maps 1,055 basins. Table 1 uses 597 with complete covariates. The final row correlates native richness with residual established non-native counts after environmental and human adjustments. Spearman ρ = −0.034, p = 0.400 fails the table’s Bonferroni criterion of p < 0.006. The acceptance row (ρ = 0.093, p = 0.062) uses different controls. The workbook’s Questioned label is compatible with a lack of support. The result gives little evidence for either direction and cannot resolve local competition. The [correction](../../docs/validation.md#source-audit) concerns Dataset S1.

## Evidence display in version 1.3.0

OpenAI Codex, 17 December 2026. Each record now carries an interpretation in `E.reason` and a source key in `E.primarySource`. The two richness comparisons in Capers and both Gu records use short excerpts checked against the original PDFs. The density example uses the Najas minor coefficient and its first p column in Table 1B. The basin comparison uses the final row of Table 1. The slider in Key differences uses hypothetical catch weights to explain the denominator and contributes no data to either regression. No scientific verdict changed.

## Extraction audit · 21 December 2026

OpenAI Codex re-extracted the numerical fields from the three local PDF editions and compared the assembled collection with the release hash above. The [nine source passages](../processed/results.json) feed all six plots and the comparison rows. The [source checks](../../scripts/extract_sources.py) use a separate layout-preserving text pass. The original paper-level labels and test judgments predate the [paired extraction trial](../../experiments/staged/).

The visual check covered Capers’ Figure 2C, Table 1B and Figure 3, Gu’s Figures 4–6 and Leprieur’s Table 1. It confirmed the rounding of the lake correlation, the three marked density declines, the distinct response units and negative slopes in Gu, and the negative sign and adjusted criterion in Leprieur. The growth sample size, possible dependence between observations and Gu’s five-site discrepancy remain unresolved. This was an AI-assisted check. Independent review is pending.

## Independent review procedure

A second reader should first record the prediction, sample, measurement, estimate, uncertainty and judgment directly from each paper. Compare with the corresponding H/O/C/E fields afterwards. Prioritize the two p columns in Capers, the experimental unit in Gu and the adjustment sets in Leprieur. For each record append the reader’s name, actual review date, field and page, agreement or discrepancy, resolution and remaining uncertainty. Preserve unresolved disagreements. Rebuild and test any corrections before using the records as evaluation references.
