# Qwen2.5 7B extraction with Mistral 7B v0.3 interpretation

We ran 18 new calls on six tests from three papers. Qwen supplied scope and result. Mistral saw the same excerpts and the schema-valid Qwen drafts, marked unverified. Automatic flags were recorded without correcting answers. Both models used Q4_K_M, temperature 0, seed 42 and 384 output tokens per call.

Qwen repeated 12/12 individual-run requests with identical prompt hashes, replies and stop reasons. The individual scores come from the [prior checkpoint trial](checkpoints.md). Seconds sum request times including tunnel latency and exclude loading and switching.

| Pipeline | Fields | Non-null | Value | Citation | Verdict | All nine | Invalid calls | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen single | 34/54 | 29/47 | 5/6 | 3/6 | 3/6 | 0/6 | 0 | 39.7 |
| Qwen staged | 40/54 | 36/47 | 6/6 | 4/6 | 2/6 | 0/6 | 3 | 89.0 |
| Mistral single | 34/54 | 28/47 | 5/6 | 3/6 | 4/6 | 0/6 | 0 | 51.9 |
| Mistral staged | 36/54 | 33/47 | 5/6 | 3/6 | 5/6 | 0/6 | 0 | 81.2 |
| Hybrid | 42/54 | 38/47 | 6/6 | 4/6 | 4/6 | 0/6 | 0 | 58.4 |

## Staged verdicts

| Test | Reference | Qwen | Mistral | Hybrid | Hybrid field mismatches |
|---|---|---|---|---|---|
| capers/lakes | Neutral | Missing | Neutral | Neutral | evidence_source |
| capers/plots | Neutral | Missing | Contradicts | Contradicts | verdict |
| capers/density | Neutral | Supports | Neutral | Supports | design, response_unit, evidence_source, verdict |
| gu/growth | Supports | Missing | Supports | Supports | response_unit, n |
| gu/survey | Supports | Supports | Supports | Supports | response_unit, p |
| leprieur/basins | Neutral | Neutral | Neutral | Neutral | response_unit, p |

## Hybrid field agreement

- design 5/6
- statistic 6/6
- value 6/6
- statistic_unit 6/6
- response_unit 2/6
- n 5/6
- p 4/6
- evidence_source 4/6
- verdict 4/6

The reference uses AI-assisted judgments without independent scientific review. The six cases share data, and model selection used earlier results on these same cases. No free-text rationale receives a score.

[Recorded calls and flags](hybrid.json) · [Protocol](README.md#hybrid-experiment)
