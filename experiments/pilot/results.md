# Paired extraction scores

This exploratory comparison measures agreement with six AI-assisted records that lack independent scientific review.
Each pair shows **zero-shot / one-shot** as separate fractions. A dash means no eligible fields.
Counts include correct nulls. Missed, unsupported and invalid count errors. Lower is better for these three.

| Metric | All | Capers | Gu | Leprieur |
|---|---|---|---|---|
| exact | 30/54 → 26/54 | 15/27 → 11/27 | 10/18 → 10/18 | 5/9 → 5/9 |
| reported | 27/50 → 26/50 | 12/24 → 11/24 | 10/17 → 10/17 | 5/9 → 5/9 |
| unavailable | 3/4 → 0/4 | 3/3 → 0/3 | 0/1 → 0/1 | — → — |
| complete | 40/50 → 48/50 | 20/24 → 24/24 | 12/17 → 15/17 | 8/9 → 9/9 |
| all_correct | 0/6 → 0/6 | 0/3 → 0/3 | 0/2 → 0/2 | 0/1 → 0/1 |
| missed | 3/6 → 0/6 | 2/3 → 0/3 | 1/2 → 0/2 | 0/1 → 0/1 |
| unsupported | 1/6 → 0/6 | 1/3 → 0/3 | 0/2 → 0/2 | 0/1 → 0/1 |
| invalid | 0/6 → 0/6 | 0/3 → 0/3 | 0/2 → 0/2 | 0/1 → 0/1 |
| statistic | 4/6 → 4/6 | 1/3 → 1/3 | 2/2 → 2/2 | 1/1 → 1/1 |
| value | 2/6 → 3/6 | 1/3 → 2/3 | 1/2 → 1/2 | 0/1 → 0/1 |
| unit | 1/6 → 1/6 | 0/3 → 0/3 | 1/2 → 0/2 | 0/1 → 1/1 |
| n | 4/6 → 4/6 | 2/3 → 2/3 | 1/2 → 1/2 | 1/1 → 1/1 |
| p | 2/6 → 0/6 | 2/3 → 0/3 | 0/2 → 0/2 | 0/1 → 0/1 |
| page | 6/6 → 4/6 | 3/3 → 2/3 | 2/2 → 2/2 | 1/1 → 0/1 |
| locator | 2/6 → 2/6 | 2/3 → 1/3 | 0/2 → 0/2 | 0/1 → 1/1 |
| inference | 4/6 → 6/6 | 2/3 → 3/3 | 1/2 → 2/2 | 1/1 → 1/1 |
| verdict | 5/6 → 2/6 | 2/3 → 0/3 | 2/2 → 2/2 | 1/1 → 0/1 |

**Exact** counts all nine fields. **Reported** scores non-null targets. **Unavailable** scores required nulls. **Complete** counts populated non-null targets regardless of correctness. **All_correct** requires every field. **Missed** counts invalid responses or missing statistic/value. **Unsupported** counts unwarranted causal claims.

## Matched tasks

| Test | Exact fields | Fixed by example | Lost with example |
|---|---|---|---|
| capers/lakes | 6/9 → 6/9 | locator | verdict |
| capers/plots | 4/9 → 2/9 | — | locator, p |
| capers/density | 5/9 → 3/9 | inference, value | locator, p, page, verdict |
| gu/growth | 4/9 → 5/9 | inference | — |
| gu/survey | 6/9 → 5/9 | — | unit |
| leprieur/basins | 5/9 → 5/9 | locator, unit | page, verdict |

## Disagreements

Every listed difference was detected by reference comparison. The last column indicates whether structural validation also rejected the response.

| Test | Condition | Field | Reference | Returned | Schema or finish failure |
|---|---|---|---|---|---|
| capers/lakes | zero | unit | `"unitless"` | `"percent"` | no |
| capers/lakes | zero | p | `"=0.96"` | `null` | no |
| capers/lakes | zero | locator | `"Fig 2C"` | `null` | no |
| capers/lakes | one | unit | `"unitless"` | `"percent"` | no |
| capers/lakes | one | p | `"=0.96"` | `"0.96"` | no |
| capers/lakes | one | verdict | `"Neutral"` | `"Supports"` | no |
| capers/plots | zero | statistic | `"count"` | `"r"` | no |
| capers/plots | zero | value | `16` | `null` | no |
| capers/plots | zero | unit | `"lakes"` | `"unitless"` | no |
| capers/plots | zero | n | `60` | `5644` | no |
| capers/plots | zero | verdict | `"Neutral"` | `"Supports"` | no |
| capers/plots | one | statistic | `"count"` | `"r"` | no |
| capers/plots | one | value | `16` | `0.19` | no |
| capers/plots | one | unit | `"lakes"` | `"percent"` | no |
| capers/plots | one | n | `60` | `5644` | no |
| capers/plots | one | p | `null` | `"null"` | no |
| capers/plots | one | locator | `null` | `"Fig 3B"` | no |
| capers/plots | one | verdict | `"Neutral"` | `"Supports"` | no |
| capers/density | zero | statistic | `"count"` | `"r"` | no |
| capers/density | zero | value | `3` | `null` | no |
| capers/density | zero | unit | `"species"` | `"percent"` | no |
| capers/density | zero | inference | `"association"` | `"richness_causes"` | no |
| capers/density | one | statistic | `"count"` | `"percent"` | no |
| capers/density | one | unit | `"species"` | `"percent"` | no |
| capers/density | one | p | `null` | `"significant"` | no |
| capers/density | one | page | `7` | `6` | no |
| capers/density | one | locator | `"Fig 3"` | `"Table 1"` | no |
| capers/density | one | verdict | `"Neutral"` | `"Supports"` | no |
| gu/growth | zero | unit | `"g/g"` | `"g"` | no |
| gu/growth | zero | n | `null` | `60` | no |
| gu/growth | zero | p | `"<0.001"` | `null` | no |
| gu/growth | zero | locator | `"Fig 6"` | `null` | no |
| gu/growth | zero | inference | `"treatment"` | `"association"` | no |
| gu/growth | one | unit | `"g/g"` | `"g"` | no |
| gu/growth | one | n | `null` | `16` | no |
| gu/growth | one | p | `"<0.001"` | `"0.001"` | no |
| gu/growth | one | locator | `"Fig 6"` | `null` | no |
| gu/survey | zero | value | `0.458` | `null` | no |
| gu/survey | zero | p | `"=0.004"` | `null` | no |
| gu/survey | zero | locator | `"Fig 5"` | `null` | no |
| gu/survey | one | value | `0.458` | `0.988` | no |
| gu/survey | one | unit | `"kg"` | `"percent"` | no |
| gu/survey | one | p | `"=0.004"` | `null` | no |
| gu/survey | one | locator | `"Fig 5"` | `"Figure 3"` | no |
| leprieur/basins | zero | value | `-0.034` | `0.034` | no |
| leprieur/basins | zero | unit | `"unitless"` | `"percent"` | no |
| leprieur/basins | zero | p | `"=0.400"` | `"0.400"` | no |
| leprieur/basins | zero | locator | `"Table 1"` | `null` | no |
| leprieur/basins | one | value | `-0.034` | `0.264` | no |
| leprieur/basins | one | p | `"=0.400"` | `"0.0001"` | no |
| leprieur/basins | one | page | `4` | `6` | no |
| leprieur/basins | one | verdict | `"Neutral"` | `"Supports"` | no |

## Local inference usage

| Condition | Prompt tokens | Generated tokens | Seconds |
|---|---|---|---|
| zero | 3869 | 384 | 62.72 |
| one | 4805 | 404 | 74.36 |
