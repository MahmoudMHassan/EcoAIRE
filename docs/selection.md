# Selecting three freshwater publications

Use [the biotic resistance workbook](https://v2020.hi-knowledge.org/invasion-biology/excel/Hi-K_Biotic_resistance.xlsx), sheet *Relevant papers*. Screen titled rows by AF. Normalize case and whitespace. Separate freshwater-only entries from mixed habitats. Group by title and year within each set, retaining every original row.

Of 170 titled entries, 15 freshwater-only rows represent 14 papers. Rows 14 and 15 describe different outcomes. Five mixed-habitat entries represent five more papers. The [candidate list](../data/processed/candidates.csv) retains row-level expert annotations.

The [screening script](../scripts/screen_workbook.py) checks that the titled rows span 4–173 and validates headers B, C, E, F, G and AF. It reads the habitat labels as words separated by “and”. An unfamiliar habitat stops the audit. Rows 14 and 15 must share a publication key and retain establishment success and abundance as separate outcomes. Each selected title and year must match exactly one freshwater-only row. If a future selection includes a paper with multiple outcomes, review the outcome choice and extend the join explicitly.

We selected [three contrasts](../data/annotations/selection.json) with accessible methods and results. Capers varies spatial scale and vegetation measure, Gu combines two designs and Leprieur adjusts for six covariates. Only these papers received full-text review. Other candidates remain unevaluated.
