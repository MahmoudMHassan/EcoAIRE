# Extraction trials

Can a model find the right number in a paper and explain what it means for biotic resistance? We tested open-weight models on [six ecological tests from three papers](../README.md#publications). The [explorer](../README.md) uses reviewed records. These experiments show where automated extraction helped and where it needed correction.

## What we compared

We gave each model a question and excerpts from the paper. In the **single prompt** condition, the model described the study, extracted the result and interpreted it in one reply. In the **staged** condition, it answered those questions in sequence, passing each draft to the next step. We also tried splitting those steps between models.

Each test has nine scored fields, including the numerical value, sample size, citation and verdict. **Fields** counts matches with the reviewed reference across all six tests. **Verdicts** shows how often the model agreed that the evidence supported, contradicted or was neutral toward the prediction. The verdict is one of the nine fields.

| Approach | Fields | Verdicts |
|---|---:|---:|
| Qwen2.5 7B, single prompt | 34/54 | 3/6 |
| Qwen2.5 7B, staged | 40/54 | 2/6 |
| Mistral 7B v0.3, single prompt | 34/54 | 4/6 |
| Mistral 7B v0.3, staged | 36/54 | 5/6 |
| Qwen extracts, Mistral interprets | 42/54 | 4/6 |
| Qwen extracts, Python checks the evidence, Mistral interprets | 51/54 | 4/6 |

[Individual and paired model results](staged/hybrid.md) · [Evidence checks and explanations](staged/validated.md) · [Scoring rules](staged/README.md#reading-the-scores)

## Why the distinction matters

For Gu’s tilapia growth experiment, Qwen extracted the correct R² of **0.673**. Mistral reached the expected verdict but explained it using **0.798**, the R² for tilapia’s share of the river catch. The verdict score alone missed that error.

We repeated the trial with Python checks against selected PDF passages and asked Mistral to interpret one analysis at a time. Nine field corrections raised agreement from 42/54 to 51/54. Mistral explained both Gu results correctly. The same two Capers verdicts still differed from the reference.

We changed the evidence checks and interpretation prompt together, so we cannot separate their effects. We also knew the six cases when designing the prompts. These scores describe agreement on those cases and cannot predict performance on new papers.

## Other questions we tested

- **Does a worked example help?** In the [prompting pilot](pilot/README.md), adding an example increased the number of expected fields filled from 40/50 to 48/50, but [overall agreement](pilot/results.md) fell from 30/54 to 26/54. The pilot used hand-selected passages and different questions. Compare the two strategies within that pilot.
- **Does breaking the task into steps help a smaller model?** Keyword search found all six target results and three of six context passages. With Qwen2.5 1.5B, [staging](staged/results.md) improved field agreement from 17/54 to 22/54 while verdict agreement fell from 4/6 to 1/6.
- **How much does model choice matter?** The [four-model comparison](staged/checkpoints.md) covers Llama 3.2 3B, Mistral 7B and two sizes of Qwen2.5. We also tested [additional model versions](staged/windows.md), [Phi-3 Mini’s ability to return structured answers](staged/README.md#phi-3-mini-compatibility-trial) and [the same evidence checks across models](staged/README.md#comparing-the-same-source-corrections).

## Replay the experiments

After [setup](../README.md#rebuild-and-test), run these commands from the repository root. They use archived responses and require no model downloads.

| Command | What it checks |
|---|---|
| `make pilot-score` | Compare prompts with and without a worked example. |
| `make staged-score` | Compare single and staged responses for each ecological test. |
| `make check` | Verify saved reports, including the paired models and evidence checks. |
| `make download-sources && make verify` | Retrieve the [source files](../docs/validation.md#download-and-verify-the-originals) and reconstruct the passages and prompts. |

[Detailed protocol](staged/README.md) · [Review another publication](staged/README.md#review-another-publication)
