# Four Q4_K_M checkpoints

The same six questions and retrieved excerpts went to each Studio model. Matches use the [original scoring rules](README.md#reading-the-scores). A missing or invalid call earns zero for its fields. Seconds include tunnel latency and exclude loading.

The Windows switcher verified the [Ollama digests](checkpoints.json) before inference. Each model received 24 requests. The six cases were known when designing the prompts. Scores measure agreement with the AI-assisted reference.

| Model | Arm | Fields | Non-null | Statistic | Value | Citation | Verdict | Complete records | Invalid calls | Seconds |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [ollama/llama3.2:3b-instruct-q4_K_M](windows/llama3.2-3b-instruct-q4_K_M.json) | single | 21/54 | 15/47 | 4/6 | 1/6 | 3/6 | 3/6 | 0/6 | 0 | 12.9 |
| [ollama/llama3.2:3b-instruct-q4_K_M](windows/llama3.2-3b-instruct-q4_K_M.json) | staged | 21/54 | 16/47 | 3/6 | 1/6 | 4/6 | 3/6 | 0/6 | 0 | 19.7 |
| [ollama/mistral:7b-instruct-v0.3-q4_K_M](windows/mistral-7b-instruct-v0.3-q4_K_M.json) | single | 34/54 | 28/47 | 4/6 | 5/6 | 3/6 | 4/6 | 0/6 | 0 | 51.9 |
| [ollama/mistral:7b-instruct-v0.3-q4_K_M](windows/mistral-7b-instruct-v0.3-q4_K_M.json) | staged | 36/54 | 33/47 | 6/6 | 5/6 | 3/6 | 5/6 | 0/6 | 0 | 81.2 |
| [ollama/qwen2.5:7b-instruct-q4_K_M](windows/qwen2.5-7b-instruct-q4_K_M.json) | single | 34/54 | 29/47 | 5/6 | 5/6 | 3/6 | 3/6 | 0/6 | 0 | 39.7 |
| [ollama/qwen2.5:7b-instruct-q4_K_M](windows/qwen2.5-7b-instruct-q4_K_M.json) | staged | 40/54 | 36/47 | 6/6 | 6/6 | 4/6 | 2/6 | 0/6 | 3 | 89.0 |
| [ollama/qwen2.5:1.5b-instruct-q4_K_M](windows/qwen2.5-1.5b-instruct-q4_K_M.json) | single | 16/54 | 14/47 | 4/6 | 1/6 | 4/6 | 2/6 | 0/6 | 0 | 10.3 |
| [ollama/qwen2.5:1.5b-instruct-q4_K_M](windows/qwen2.5-1.5b-instruct-q4_K_M.json) | staged | 19/54 | 18/47 | 3/6 | 2/6 | 5/6 | 3/6 | 0/6 | 0 | 14.2 |

## Effect of a leading p

The original scorer expects the operator and number. This secondary check removes only a leading p or P before an operator. For example, P = 0.96 becomes = 0.96. The primary scores above remain unchanged.

| Model | Single matches out of 54 | Staged matches out of 54 |
|---|---:|---:|
| ollama/llama3.2:3b-instruct-q4_K_M | 21 | 21 |
| ollama/mistral:7b-instruct-v0.3-q4_K_M | 34 | 36 |
| ollama/qwen2.5:7b-instruct-q4_K_M | 34 | 40 |
| ollama/qwen2.5:1.5b-instruct-q4_K_M | 16 | 19 |

## ollama/llama3.2:3b-instruct-q4_K_M

| Test | Reference | Single | Staged |
|---|---|---|---|
| capers/lakes | r 0.006 · Neutral | r — · Neutral | r -0.19 · Neutral |
| capers/plots | count 16 · Neutral | count 16 · Contradicts | r -0.19 · Contradicts |
| capers/density | count 3 · Neutral | percent — · Supports | R2 — · Contradicts |
| gu/growth | R2 0.673 · Supports | R2 — · Supports | R2 0.673 · Supports |
| gu/survey | R2 0.458 · Supports | R2 — · Supports | R2 0.798 · Supports |
| leprieur/basins | rho -0.034 · Neutral | r — · Supports | r — · Contradicts |

## ollama/mistral:7b-instruct-v0.3-q4_K_M

| Test | Reference | Single | Staged |
|---|---|---|---|
| capers/lakes | r 0.006 · Neutral | count — · Neutral | r -0.006 · Neutral |
| capers/plots | count 16 · Neutral | count 16 · Supports | count 16 · Contradicts |
| capers/density | count 3 · Neutral | count 3 · Supports | count 3 · Neutral |
| gu/growth | R2 0.673 · Supports | R2 0.673 · Supports | R2 0.673 · Supports |
| gu/survey | R2 0.458 · Supports | R2 0.458 · Supports | R2 0.458 · Supports |
| leprieur/basins | rho -0.034 · Neutral | r -0.034 · Neutral | rho -0.034 · Neutral |

## ollama/qwen2.5:7b-instruct-q4_K_M

| Test | Reference | Single | Staged |
|---|---|---|---|
| capers/lakes | r 0.006 · Neutral | r 0.006 · Contradicts | r 0.006 · — |
| capers/plots | count 16 · Neutral | r -0.19 · Supports | count 16 · — |
| capers/density | count 3 · Neutral | count 3 · Supports | count 3 · Supports |
| gu/growth | R2 0.673 · Supports | R2 0.673 · Supports | R2 0.673 · — |
| gu/survey | R2 0.458 · Supports | R2 0.458 · Supports | R2 0.458 · Supports |
| leprieur/basins | rho -0.034 · Neutral | rho -0.034 · Neutral | rho -0.034 · Neutral |

## ollama/qwen2.5:1.5b-instruct-q4_K_M

| Test | Reference | Single | Staged |
|---|---|---|---|
| capers/lakes | r 0.006 · Neutral | r — · Supports | r 0.01 · Neutral |
| capers/plots | count 16 · Neutral | r — · Supports | r -0.19 · Neutral |
| capers/density | count 3 · Neutral | count — · Supports | r 0.01 · Supports |
| gu/growth | R2 0.673 · Supports | R2 — · Supports | R2 0.673 · Neutral |
| gu/survey | R2 0.458 · Supports | R2 0.458 · Supports | R2 0.458 · Neutral |
| leprieur/basins | rho -0.034 · Neutral | r — · Supports | R2 0.175 · Neutral |
