# Checking Gu’s survey figures

Run `make check-gu` offline to replay the [marker readings and calculations](../scripts/gu_figures.py). The regular dataset checks also run the figure audit. The explorer retains the paper’s reported values. Approximate coordinates never enter the exported study records.

## What the plots show

[Gu et al. (2014), 07p7](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=7) plot the same 16 surveys at five sites using two measures of catch. The horizontal axis counts fish species. A change in the mass of other fish can change tilapia’s share even if tilapia mass stays constant. Both published slopes are negative.

| Source | Response | Points | Reported R² | Approximate R² | Slope sign |
|---|---|---:|---:|---:|---|
| Figure 4 | ln(tilapia catch mass / total catch mass) | 16 | 0.798 | 0.79823 | Negative |
| Figure 5 | Tilapia catch mass in kg | 16 | 0.458 | 0.45735 | Negative |
| Figure 3 · separate site comparison | Log catch share | 5 | 0.988 | 0.98831 | Negative |
| Calculation from printed means | Log of the ratio of site means | 5 | — | 0.80021 | Positive |

![Approximate fits to the two survey plots, the separate site plot and a calculation from site means](gu-figures.png)

## Recheck the readings

1. Obtain the edition of `gu.pdf` in the [manifest](../data/manifest.json). With the four original files present, `make verify` checks the file hashes, printed summaries, regression results and figure captions.
2. From the repository root, use Poppler to extract the original images into a temporary directory. The outputs in order are Figures 3, 4 and 5, measuring 648 × 524, 668 × 533 and 666 × 510 pixels.

   ```sh
   images=$(mktemp -d)
   pdfimages -f 6 -l 7 -png data/raw/gu.pdf "$images/point"
   printf '%s\n' "$images"
   ```

3. Inspect the centers of the open circles in original image pixels, measured from the top left. Ignore the printed fit lines. Compare against `PIXELS`. Codex read the centers manually during the AI-assisted review. Independent verification is pending.
4. The script maps two labeled ticks per axis to linear coordinates and reverses the downward image y-axis. It uses unrounded coordinates for simple linear fits with an intercept. Only the comparison of the two survey richness distributions rounds x to whole species. Matching distributions do not identify individual surveys.
5. The checks require distinct markers, the expected counts, a negative slope and absolute R² differences at most 0.001. This tolerance was chosen after reading these figures to accommodate pixel placement and printed rounding. It is a regression check for this transcription, without inferential significance. Dropping each marker in turn preserves the negative slope. This sensitivity check cannot account for repeated sites or recover original observations.

## Why Figure 3 stays separate

[Pages 07p5–6](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=5) list mean catches and species counts for Meihua, Huazhou, Shaoguan, Huizhou and Zhaoqing. Pairing those numbers in printed order and taking ln(mean tilapia mass / mean total mass) gives a positive slope. The [Figure 3](https://www.kmae-journal.org/articles/kmae/pdf/2014/03/kmae140013.pdf#page=6) markers give a negative slope. The second point also appears near 31 species, while the text lists 32. We preserve both readings without changing their order.

A ratio of means can differ from a mean of ratios. The paper does not supply enough intermediate data to resolve the discrepancy or identify its cause. No correction to the paper is inferred. Only the survey-level comparisons in Figures 4 and 5 inform the catch assessment. The growth experiment in Figure 6 is a separate test.
