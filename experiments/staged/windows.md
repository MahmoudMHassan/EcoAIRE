# Windows extraction trials

The same six questions and retrieved excerpts went to each Studio model. Matches use the [original scoring rules](README.md#reading-the-scores). A missing or invalid call earns zero for its fields. Seconds include tunnel latency and exclude loading.

The first two default qwen3.8 requests spent all 384 output tokens on reasoning. We stopped that attempt and repeated the six cases with reasoning disabled for this model. The table covers completed runs only. [Setup and limitations](README.md#repeat-on-windows-with-unsloth-studio)

| Model | Arm | Fields | Non-null | Statistic | Value | Citation | Verdict | Complete records | Invalid calls | Seconds |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [ollama/llama3.2:latest](windows/llama32.json) | single | 21/54 | 15/47 | 4/6 | 1/6 | 3/6 | 3/6 | 0/6 | 0 | 12.8 |
| [ollama/llama3.2:latest](windows/llama32.json) | staged | 21/54 | 16/47 | 3/6 | 1/6 | 4/6 | 3/6 | 0/6 | 0 | 20.4 |
| [ollama/qwen:latest](windows/qwen.json) | single | 9/54 | 7/47 | 3/6 | 0/6 | 2/6 | 1/6 | 0/6 | 3 | 22.3 |
| [ollama/qwen:latest](windows/qwen.json) | staged | 20/54 | 17/47 | 5/6 | 3/6 | 3/6 | 1/6 | 0/6 | 6 | 32.2 |
| [ollama/qwen3.8:latest](windows/qwen38.json) | single | 45/54 | 38/47 | 6/6 | 6/6 | 5/6 | 5/6 | 0/6 | 0 | 314.4 |
| [ollama/qwen3.8:latest](windows/qwen38.json) | staged | 42/54 | 35/47 | 6/6 | 6/6 | 5/6 | 4/6 | 0/6 | 0 | 452.1 |

## Effect of a leading p

The original scorer expects the operator and number. This secondary check removes only a leading p or P before an operator. For example, P = 0.96 becomes = 0.96. The primary scores above remain unchanged.

| Model | Single matches out of 54 | Staged matches out of 54 |
|---|---:|---:|
| ollama/llama3.2:latest | 21 | 21 |
| ollama/qwen:latest | 9 | 20 |
| ollama/qwen3.8:latest | 47 | 44 |

## ollama/llama3.2:latest

| Test | Reference | Single | Staged |
|---|---|---|---|
| capers/lakes | r 0.006 · Neutral | r — · Neutral | r -0.19 · Neutral |
| capers/plots | count 16 · Neutral | count 16 · Contradicts | r -0.19 · Contradicts |
| capers/density | count 3 · Neutral | percent — · Supports | R2 — · Contradicts |
| gu/growth | R2 0.673 · Supports | R2 — · Supports | R2 0.673 · Supports |
| gu/survey | R2 0.458 · Supports | R2 — · Supports | R2 0.798 · Supports |
| leprieur/basins | rho -0.034 · Neutral | r — · Supports | r — · Contradicts |

## ollama/qwen:latest

| Test | Reference | Single | Staged |
|---|---|---|---|
| capers/lakes | r 0.006 · Neutral | r — · — | r 0.006 · — |
| capers/plots | count 16 · Neutral | — — · — | count 12 · — |
| capers/density | count 3 · Neutral | count 5 · Neutral | count 3 · — |
| gu/growth | R2 0.673 · Supports | — — · — | R2 0.673 · Supports |
| gu/survey | R2 0.458 · Supports | R2 — · — | R2 0.673 · — |
| leprieur/basins | rho -0.034 · Neutral | — — · — | r 0.0001 · — |

## ollama/qwen3.8:latest

| Test | Reference | Single | Staged |
|---|---|---|---|
| capers/lakes | r 0.006 · Neutral | r 0.006 · Neutral | r 0.006 · Neutral |
| capers/plots | count 16 · Neutral | count 16 · Supports | count 16 · Supports |
| capers/density | count 3 · Neutral | count 3 · Neutral | count 3 · Supports |
| gu/growth | R2 0.673 · Supports | R2 0.673 · Supports | R2 0.673 · Supports |
| gu/survey | R2 0.458 · Supports | R2 0.458 · Supports | R2 0.458 · Supports |
| leprieur/basins | rho -0.034 · Neutral | rho -0.034 · Neutral | rho -0.034 · Neutral |
