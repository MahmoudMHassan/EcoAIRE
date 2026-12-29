# Does one example help extract freshwater evidence?

This exploratory pilot compares two prompts on six targeted questions from three papers. The [scoring reference](reference.json) uses selected fields from the frozen [v1.3.0 records](studies-1.3.0.json). These AI-assisted judgments have no independent scientific assessment. Scores measure agreement with those records.

[Scores and every disagreement](results.md) · [Error review](review.md) · [Raw responses](outputs/) · [Evaluation targets](reference.json)

## Replay the scores

Use the repository's [normal Python setup](../../README.md#rebuild-and-test). From the repository root run

```sh
make pilot-score
.venv/bin/python -m experiments.pilot.score --check
```

The first command prints the report. The second compares that report with the saved copy. Neither command needs the PDFs, weights, internet access or a service key. The scorer rejects missing and duplicate responses, mismatched model or prompt identifiers and changes to archived response files. The [tests](../../tests/test_pilot.py) cover invalid JSON, p-value operators, numeric substitution, unjustified inference and missingness.

## Design

- The six [questions](tasks.json) target one result per reviewed test. Each JSON triple specifies PDF page, first line and last line in the full Poppler 24.02 `pdftotext -raw` output, counting from one. The [input builder](protocol.py) verifies source hashes and pages, normalizes whitespace, expands ligatures and repairs statistical symbols in these editions. Prompt hashes detect changes to extraction. No full-text caches are distributed.
- Each call receives the same [instructions](instructions.txt), source passages, question and [output schema](schema.json) for its pair. The one-shot condition inserts a single user and assistant exchange with a [worked example](example.json) adapted from [Tanner et al. (2013), p. 3, Fig. 3b](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0067271). It illustrates a foliage insect comparison in invaded versus uninvaded plots. This paper is outside the evaluation and the app.
- A local Qwen2.5-1.5B-Instruct Q4_K_M model used CPU inference, ChatML, schema-constrained JSON, temperature 0, seed 42 and a 240-token output cap. Conditions alternate first position across tasks. Every call starts with a fresh conversation. The model receives no saved answers or other trial outputs. Source selection and questions were informed by the reviewed records. Pretraining exposure is unknown.
- [Freeze metadata](freeze.json) records the prompts, model configuration, reference, [scoring rules](metrics.py) and source identifiers before inference. These hashes detect changes and do not establish independent preregistration. The [response hashes](outputs.sha256.json) were recorded after inference. The report renderer aggregates the frozen metrics.
- This is guided extraction with one completion per condition per question. It cannot measure open-ended discovery, performance on unseen papers or a stable effect of one-shot prompting. The tests share papers and fields. Different demonstrations, model sizes and decoding settings could give different results.

## What counts as correct

Each task contributes nine equally weighted fields. Comparisons use exact numeric values and discrete labels. P-values require the right operator, with whitespace and trailing decimal zeros ignored. Locator matching ignores capitalization, periods and whitespace and treats Figure and Fig as equivalent. The PDF page is where the numerical result appears in the supplied text. The linked figure may appear later. A correlation is unitless. For R² the requested unit belongs to the response variable. A count uses the entities counted.

The four expected nulls are the within-lake aggregate p-value and locator, the density summary p-value and the unreported growth regression sample size. An explicit JSON null receives credit for missing information. A string containing “null” does not. A malformed or truncated response receives zero across all fields. A missed target lacks a statistic or value or fails structural validation. An incorrect filled answer can still count as complete. Exact scores include correct nulls. Consult the separate reported and unavailable rows before interpreting the total.

For Capers, the two summaries target counts of negative within-lake correlations and species with significant declines. Gu’s survey target is total mass R² with the ratio and site summaries as distractors. Gu’s growth target is the authors’ regression. Leprieur’s target is the resistance row. A treatment interpretation on an observational test, or a claim that richness alone caused a result anywhere, counts as unsupported. These checks cover structured fields only.

## Optional fresh local run

Use the three original PDFs in [data/raw](../../docs/validation.md#source-audit), the weights specified in the [model manifest](model.json) and Python 3.12. The tested Linux setup compiled the runtime from source with a C++ compiler and OpenMP. Two prebuilt wheels failed to load against the local C library before any evaluation call. The working environment uses llama-cpp-python 0.3.16. Model weights require about 1.12 GB on disk. Inference uses local CPU time and electricity with no API charges. The table at the end of the report records tokens and elapsed inference time excluding setup.

```sh
python3 -m venv data/raw/pilot-env
CMAKE_BUILD_PARALLEL_LEVEL=6 CMAKE_ARGS="-DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_OPENMP=ON -DLLAMA_CURL=OFF" \
  data/raw/pilot-env/bin/python -m pip install --no-binary llama-cpp-python -r experiments/pilot/requirements.txt
mkdir -p data/raw/models
model_url=$(python3 -c 'import json, sys
print("https://huggingface.co/{repo}/resolve/{revision}/{file}".format(**json.load(sys.stdin)))' < experiments/pilot/model.json)
curl -fL "$model_url" -o data/raw/models/qwen.gguf
data/raw/pilot-env/bin/python -m experiments.pilot.infer data/raw/pilot-rerun
.venv/bin/python -m experiments.pilot.score --outputs data/raw/pilot-rerun
```

The runner checks the model SHA-256 before loading it and requires a new output directory. If Poppler generates different text, compare the edition and line boundaries before starting a new version. Hardware and library differences can change generated responses. For archival comparisons replay the saved responses. An independent evaluation should use a new version after a second reader checks the reference, with fresh held-out tasks if the prompt is revised.
