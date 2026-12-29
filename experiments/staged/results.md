# Can Qwen recover the result behind each comparison?

One combined request and three successive requests received the same excerpts per test. The scores measure agreement with the AI-assisted EcoAIRE 1.3.0 dataset, which has no independent scientific review.

## Retrieval

A hit requires a single excerpt to cover the indicated lines on the PDF page. The second span checks one additional fact needed to read the result. Letters identify retrieved excerpts. A dash indicates missing coverage.

| Test | Result | Hit | Context or measurement | Hit | Check |
|---|---|---|---|---|---|
| capers/lakes | [p. 4, L6–9](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=4) | A | [p. 3, L89–92](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=3) | B | Which lakes entered the inventory comparison? |
| capers/plots | [p. 3, L98–100](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=3) | A, B | [p. 3, L17–21](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=3) | C | Which correlations received the Bonferroni adjustment? |
| capers/density | [p. 7, L31–32](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=7) | A | [p. 3, L54–57](https://portal.ct.gov/-/media/CAES/OAIS/Publications/Community-Structure/CapersEcologypdf.pdf#page=3) | — | How did a plot receive its density rank? |
| gu/growth | [p. 6, L21–23](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=6) | B | [p. 4, L51–52](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=4) | C | Which formula defines relative growth? |
| gu/survey | [p. 6, L14–16](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=6) | A, B | [p. 5, L19–21](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=5) | — | Which unit did the authors report for tilapia catch? |
| leprieur/basins | [p. 4, L59](https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable#page=4) | C, B | [p. 6, L81–87](https://journals.plos.org/plosbiology/article/file?id=10.1371/journal.pbio.0060028&type=printable#page=6) | — | Which covariates entered the resistance model? |

The search located 6/6 result spans and 3/6 additional spans.

## Agreement with the app

Each row counts matches. Missing or invalid calls get no credit for their fields. The p-value operator matters. A citation match means the excerpt covers the target lines. Free-text predictions, variables, sample descriptions and reasons require review.

| Check | Single | Staged |
|---|---:|---:|
| design | 1/6 | 1/6 |
| statistic | 3/6 | 6/6 |
| value | 1/6 | 3/6 |
| statistic_unit | 1/6 | 1/6 |
| response_unit | 0/6 | 0/6 |
| n | 3/6 | 5/6 |
| p | 0/6 | 2/6 |
| evidence_source | 4/6 | 3/6 |
| verdict | 4/6 | 1/6 |
| All fields | 17/54 | 22/54 |
| Non-null fields | 16/47 | 19/47 |
| Required nulls | 1/7 | 3/7 |
| All nine in one test | 0/6 | 0/6 |

## By test

The last column names fields that differed from the reference. The target is one statistic per test. The app preserves companion analyses.

| Test | Run | Matches | Value | Verdict | Differences |
|---|---|---:|---:|---|---|
| **capers/lakes** | Reference | | 0.006 | Neutral | |
| | single | 3/9 | null | Neutral | design, value, statistic_unit, response_unit, n, p |
| | staged | 2/9 | null | Contradicts | design, value, statistic_unit, response_unit, p, evidence_source, verdict |
| **capers/plots** | Reference | | 16 | Neutral | |
| | single | 3/9 | null | Neutral | design, statistic, value, statistic_unit, response_unit, p |
| | staged | 5/9 | 60 | Contradicts | design, value, response_unit, verdict |
| **capers/density** | Reference | | 3 | Neutral | |
| | single | 5/9 | 3 | Supports | design, response_unit, p, verdict |
| | staged | 4/9 | 3 | Contradicts | design, statistic_unit, response_unit, evidence_source, verdict |
| **gu/growth** | Reference | | 0.673 | Supports | |
| | single | 4/9 | 0.798 | Supports | value, statistic_unit, response_unit, p, evidence_source |
| | staged | 5/9 | 0.673 | Contradicts | statistic_unit, response_unit, p, verdict |
| **gu/survey** | Reference | | 0.458 | Supports | |
| | single (incomplete) | 0/9 | null | — | design, statistic, value, statistic_unit, response_unit, n, p, evidence_source, verdict |
| | staged | 3/9 | 0.458 | Contradicts | design, statistic_unit, response_unit, n, p, verdict |
| **leprieur/basins** | Reference | | -0.034 | Neutral | |
| | single | 2/9 | null | Neutral | design, statistic, value, statistic_unit, response_unit, n, p |
| | staged | 3/9 | 0.4 | Neutral | design, value, statistic_unit, response_unit, p, evidence_source |

## Work per condition

| Run | Calls | Invalid calls | Prompt tokens | Generated tokens |
|---|---:|---:|---:|---:|
| single | 6 | 1 | 5916 | 1315 |
| staged | 18 | 0 | 16115 | 1221 |

[Protocol and interpretation](README.md) · [Raw calls and spans](run.json) · [Scoring targets](targets.json)

Run SHA-256 `cb89dac4eed8f8997ee6bff3ac4909e03007a7d9b5184985e313a24ed82dc626`
