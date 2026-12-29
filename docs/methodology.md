# From a freshwater hypothesis to six comparisons

**Question and selection.** Does greater native species richness limit invasion? We screened 170 titled entries in the Hi Knowledge biotic resistance workbook by habitat. Fifteen freshwater-only entries represented 14 papers. We selected Capers, Gu and Leprieur for differences in scale, design and outcome. This purposive sample supports comparison across cases. [Selection record](selection.md)

**Unit of analysis.** Create one record per test. Split when the predictor, biological outcome, spatial comparison or design changes. Keep alternative measures of the same outcome on the same sample together. The six records share data within papers.

| Field | What to take from the paper | What to decide and record |
|---|---|---|
| H · Hypothesis | Claim, aim or competing explanation | Reconstruct the prediction, direction and invasion stage. Label the wording. |
| O · Operationalization | Methods, definitions, axes and captions | Specify predictor, response, units, transformation and denominator. |
| C · Context | Organisms, habitat, sampling and design | Identify the analytical unit, exclusions, replication, adjustments and scope of inference. |
| E · Evidence | Result sentence, table row or plotted trend | Preserve estimate, sign, sample, uncertainty, p-value operator and locator. Mark calculations and unknowns. |

**From text to numbers.** We identified the relevant analyses with AI assistance. Edition-specific readers parse the selected PDF lines, including table columns. A separate check verifies printed results and citations. The build inserts the parsed numbers into the annotated records and checks the output against the [schema](../schemas/hoce.schema.json). Figure axes and interpretation require review. [Extracted values and line ranges](../data/processed/results.json)

## Comparison rules

Apply these checks independently to the stated contrast. Record all applicable labels and cite the source variables.

1. **Meaning.** Does the predictor or biological outcome change the prediction? Slower growth can coexist with successful establishment.
2. **Measurement.** With the question fixed, does its quantification change? Gu’s catch share falls if other catches rise at fixed tilapia mass.
3. **Context.** Does the population, scale or design change the scope of inference? Moving from Capers to Leprieur changes both scale and the target outcome.

**Definition sensitivity.** We proposed three readings. Require richness and the specified endpoint for a direct match. Gu measures growth. Capers measures coexistence as simultaneous occurrence in lakes or plots. Leprieur provides indirect evidence for establishment because counts lack the number of introductions. Density changes the predictor and catch estimates biomass, placing both outside these definitions. Keep original verdicts separate from relevance and never pool votes.

**Judgment.** Apply each paper’s statistical criteria to the stated prediction. Clear evidence in the predicted direction supports it, clear reverse evidence contradicts it, and mixed or inconclusive results are neutral. Keep unmeasured outcomes outside the verdict. For example, Leprieur’s adjusted ρ = −0.034 points in the predicted direction, but p = 0.400 exceeds the 0.006 threshold. Record the test as neutral alongside the authors’ conclusion and the workbook’s paper-level label. [Six decisions and limitations](../data/annotations/review.md)

**Reproduction.** Run `make check` offline or `make verify` with the original files. The [paired Qwen trial](../experiments/staged/) measures extraction agreement with these AI-assisted records. The [review log](../data/annotations/review.md) describes the scope of the AI-assisted assessment. The [validation protocol](validation.md) explains how to check the sources and the public site.
