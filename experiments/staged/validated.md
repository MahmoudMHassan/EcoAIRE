# Does source validation prevent regression mix-ups?

We ran 18 new calls. 12/12 Qwen extraction requests matched the earlier prompts, replies and stop reasons. Mistral received one selected analysis and checked evidence. The raw row pairs the original model fields from this rerun with Mistral’s new verdict. The validated row includes the Python corrections. These two rows describe the same calls.

| Run | Fields | Non-null | Values | Units of response | n | p | Citations | Verdicts | All nine |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Previous | 42/54 | 38/47 | 6/6 | 2/6 | 5/6 | 4/6 | 4/6 | 4/6 | 0/6 |
| Raw | 42/54 | 38/47 | 6/6 | 2/6 | 5/6 | 4/6 | 4/6 | 4/6 | 0/6 |
| Validated | 51/54 | 44/47 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 4/6 | 4/6 |

## Gu’s regression explanations

Each check reads the untouched reason. A missing statistic, wrong operator or value, or number from a competing regression triggers review. This diagnostic is outside the nine-field score.

- Growth · R² = 0.673, F = 39.02, p < 0.001
- Mass · R² = 0.458, F = 11.83, p = 0.004
- Share · R² = 0.798, F = 55.14, p < 0.001

### Growth

**Previous** · wrong r2, missing f, missing p, other regression: share, check ratio wording

> The linear regression between species richness and the weight ratio of Nile tilapia showed a significant and negative relationship (R2 = 0.798), indicating that an increase in fish species richness is associated with a decrease in the growth of Nile tilapia.

**Validated** · All three statistics match

> The linear regression shows a significant negative relationship between Nile tilapia growth and fish species richness, with an R² value of 0.673, indicating that 67.3% of the variation in Nile tilapia growth can be explained by fish species richness (F = 39.02, P < 0.001).


### Mass

**Previous** · All three statistics match

> The total catch of Nile tilapia was negatively related to the number of species in all 16 surveys (liner regression: F = 11.83, P = 0.004, R2 = 0.458).

**Validated** · All three statistics match

> The total catch of Nile tilapia was negatively related to the number of species in all 16 surveys, with an R² of 0.458, indicating that a higher fish richness is associated with a decrease in tilapia catch weight (F = 11.83, P = 0.004).

## Corrections and remaining differences

| Test | Verdict before → after | Reference | Python corrections | Remaining mismatches |
|---|---|---|---|---|
| capers/lakes | Neutral → Neutral | Neutral | evidence_source B → A | — |
| capers/plots | Contradicts → Supports | Neutral | — | verdict |
| capers/density | Supports → Supports | Neutral | response_unit Probability of occurrence of invasive species → None, evidence_source C → A | design, verdict |
| gu/growth | Supports → Supports | Supports | n 20 → None, response_unit grams → g/g | — |
| gu/survey | Supports → Supports | Supports | response_unit grams → kg, p < 0.001 → = 0.004 | — |
| leprieur/basins | Neutral → Neutral | Neutral | response_unit Number of non-native fish species → None, p 0.400 → = 0.400 | — |

The source rules and reference share previously reviewed analyses. The results describe these six known tests. No free-text explanation contributes to field agreement.

[Methods](README.md#source-validation) · [Raw calls and corrections](validated.json) · [Previous run](hybrid.md)
