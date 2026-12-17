# What changed with one example?

**One-shot filled more fields and matched fewer of them.** It populated 48 of 50 non-null targets, up from 40. Overall matches fell from 30/54 to 26/54. Three of the four lost matches came from the four fields that should be null. Among the 50 non-null targets alone, the difference was one match (27 versus 26). Across paired fields, the example fixed six errors and introduced ten. Neither condition matched a complete record.

One-shot returned Supports on all six tasks, the verdict in the example. Only two reference verdicts are Supports. This pattern is consistent with copying the demonstration’s label, but one demonstration and one run per question cannot identify the cause. See the [score table and complete disagreement list](results.md) and [original outputs](outputs/).

## Disagreement review

OpenAI Codex compared the saved outputs with the supplied passages and the [reviewed scientific decisions](../../data/annotations/review.md). This is an AI-assisted error analysis. Independent human adjudication remains pending.

| Task | Check against the paper | What went wrong |
|---|---|---|
| Capers, lakes | [Results, PDF p. 4](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=4), Fig. 2C | Both found r = 0.006 for 63 lakes but called it a percentage. One-shot recovered the figure and the p-value digits, omitted the equality sign and claimed support despite p = 0.96. |
| Capers, plots | [Results, PDF p. 3](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=3) | Both selected the 5,644 pooled plots instead of 60 within-lake analyses. One-shot supplied pooled r = 0.19 where the target was 16 negative associations. Its Fig 3B matches the demonstration’s locator and is absent from the passage. It also wrote the string “null”. |
| Capers, density | [Figure 3 caption, PDF p. 7](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=7) | Zero-shot overclaimed causation by richness from an observational density comparison. One-shot corrected the inference and recovered the numeral 3 but labelled it percent. Three species declined and three were inconclusive. The target count is in the caption, while the provided Table 1 heading gives sample definitions. |
| Gu, growth | [Formula, PDF p. 4](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=4) and [results, PDF p. 6](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=6) | Both recovered the published R² of 0.673 but returned g despite the relative growth ratio. Neither identified Figure 6. The 60 fish per mesocosm and ANOVA residual degrees of freedom of 16 cannot serve as the regression sample size. One-shot recognized a treatment response but omitted the less-than sign in p < 0.001. |
| Gu, survey | [Results, PDF p. 6](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=6) | Zero-shot left the value blank. One-shot attached the five-site catch-share result (R² = 0.988, Figure 3) to 16 surveys. The requested total mass regression gives R² = 0.458, p = 0.004, Figure 5. |
| Leprieur, basins | [Table 1, PDF p. 4](https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable#page=4) | Zero-shot lost the minus sign in −0.034 despite its presence in the model input. One-shot gave +0.264 from the altitudinal range row under acceptance and cited the methods page. Neither extracted the complete resistance row with p = 0.400. |

## Validation and decisions

All 12 outputs satisfied the constrained schema. Structural checks alone caught none of the 52 field disagreements. Comparison with the frozen reference flagged every difference listed in the [report](results.md). Several are formatting errors, including omitted equality signs. Others change the scientific meaning. A matching numeral can receive credit even with an incorrect unit. The per-field score must be read with the complete-record count.

Keep the curated records in the application. Check the population, statistic, sign, units, p-value operator and citation together before accepting a candidate extraction. For a follow-up, independently adjudicate the targets and test multiple balanced demonstrations on fresh papers. Retain the null cases and nearby competing rows. Treat the observed differences as case findings for this specific local model and task design.
