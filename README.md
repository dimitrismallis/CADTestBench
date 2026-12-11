# Text-to-CAD Evaluation with CADTests

### [Dimitrios Mallis](https://dimitrismallis.github.io/), [Marco Wang](https://marcowang.tech/), [Ahmet Serdar Karadeniz](https://askaradeniz.github.io/), [Elisa Ricci](https://eliricci.eu/), [Anis Kacem](https://www.uni.lu/en/person/NTAwMzU1NDVfX0FuaXMgS0FDRU0=/), [Djamila Aouada](https://www.uni.lu/snt-en/people/djamila-aouada/)

This repository contains the CADTestBench, the first test-based benchmark for Text-to-CAD, along with code for evaluating any Text-to-CAD method against CADTestBench and for computing dataset metrics.

CADTestBench is described on the paper:

> __Text-to-CAD Evaluation with CADTests__.

The benchmark data is loaded from Hugging Face by default ([`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench)).

## CADTestBench

**A test-based benchmark for Text-to-CAD evaluation.**

CADTestBench replaces geometric-similarity metrics (e.g., Chamfer Distance) with executable software tests that directly verify whether a generated CAD model satisfies the geometric and topological requirements of its prompt. Each prompt is paired with a suite of **CADTests** — Python predicates over the generated B-rep — and a model is correct only if it passes every test.


![CADTest Overview](assets/teaser.svg)

### Why test-based evaluation?

Text prompts are inherently ambiguous: many valid CAD models can satisfy the same prompt. Comparing a generation to a single reference via geometric similarity penalizes valid design variations and rewards superficially close but structurally wrong outputs. Test-based evaluation is:

- **Reference-free** — assesses prompt compliance directly, not similarity to one ground-truth solution.
- **Explicit** — every dimensional and structural requirement is a checkable constraint.
- **Interpretable** — failing tests return diagnostic messages explaining what went wrong.
- **Efficient** — deterministic, fast, no inference cost from learned evaluators.

### What's in the benchmark

- 200 CAD programs sourced from [CADPrompt](https://github.com/Kamel773/CAD_Code_Generation)
- Two prompt variants per program: *abstract* (high-level description) and *detailed* (with explicit geometric constraints)
- A suite of CADTests per prompt, synthesized and refined through mutation analysis
- Per-test metadata: requirement linkage, test type, classification rationale

## Installation

Use a **dedicated virtual environment** for this repo so CadQuery and its dependencies.

Requires **Python 3.11+**. From the repository root:

```bash
python3 -m venv cadtestenv
source cadtestenv/bin/activate 
pip install --upgrade pip setuptools wheel
pip install -e . --timeout 120 --retries 10
```

CadQuery is pinned to **`cadquery==2.8.0`** with **`cadquery-ocp==7.9.3.1.1`**. Scores depend on the OpenCascade version: other releases build a few models differently, which changes some baselines' scores by a sample or two. Install into a fresh environment so these exact versions are used.


## Quick Start in Browser

Open **[CADTestBench Viewer](https://cadtestbench-viewer.vercel.app/)** for four paper baselines (GPT-5.2 and Claude 4.6 Sonnet, abstract and detailed splits) with **preloaded** cadtest results. Browse directly in the browser.

[![CADTestBench Viewer — paper baselines and per-sample cadtests](assets/CADTestBenchViewer.png)](https://cadtestbench-viewer.vercel.app/)

## Paper Baselines

We release the generated models of every code-generating baseline in the paper's main results table, so that the paper's results can be reproduced and new methods compared against them. There are 14 method and planner combinations, each on both splits: 5,600 samples in all. Each sample has a folder with the text prompt (`prompt.txt`) and, where the method produced one, the CadQuery code generated from it (`gpt_generated.py`):

```
baselines/{method}/{planner}/{split}/generated_models/{sample_id}/
├── prompt.txt
└── gpt_generated.py
```

| Method | Planner | Folder |
|---|---|---|
| CadCodeVerify | GPT-4.1 | `baselines/CADCodeVerify/` |
| 10-shots | GPT-5.2 · Claude-4.6-Sonnet | `baselines/10-shots/{planner}/` |
| Skilled | GPT-5.2 · Claude-4.6-Sonnet | `baselines/Skilled/{planner}/` |
| ReAct | DeepSeek-V3 · Qwen3-Coder-480B · GPT-5.2 · Claude-4.6-Sonnet | `baselines/React/{planner}/` |
| ReAct + Image | GPT-5.2 | `baselines/React_Image/GPT-5.2/` |
| CADTests | GPT-5.2 · Claude-4.6-Sonnet | `baselines/CADTests/{planner}/` |
| CADTests + Log | GPT-5.2 · Claude-4.6-Sonnet | `baselines/CADTests_Log/{planner}/` |

## Run Paper Baselines

Evaluate any of the baselines from the project root, after `pip install -e .`, for example:

```bash
cadtestbench evaluate baselines/React/GPT-5.2/Abstract --partition abstract
cadtestbench evaluate baselines/CADTests/Claude-4.6-Sonnet/Detailed --partition detailed
cadtestbench evaluate baselines/CADCodeVerify/Abstract --partition abstract
```

Each command loads prompts and cadtests from [`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench). Use `--limit N` for a short run.

## Paper Baseline Results

To evaluate every baseline above on both splits and print the results table, run from the project root:

```bash
python scripts/run_all_baselines.py
```

The script runs the same `cadtestbench evaluate` command on each folder, 4 at a time by default (`--jobs N` to change; each run needs about 0.5 GB of memory), and passes `--dataset`, `--eval-root` and `--limit` through. With the pinned environment it gives the results below; IR, RS and PR are defined in [The `cadtest` metrics](#the-cadtest-metrics).

<table>
<thead>
<tr><th rowspan="2" align="left">Method</th><th rowspan="2" align="left">Planner</th><th colspan="3">Detailed</th><th colspan="3">Abstract</th></tr>
<tr><th>IR ↓</th><th>RS ↑</th><th>PR ↑</th><th>IR ↓</th><th>RS ↑</th><th>PR ↑</th></tr>
</thead>
<tbody>
<tr><td colspan="8"><b><i>Train-free baselines</i></b></td></tr>
<tr><td>CadCodeVerify</td><td>GPT-4.1</td><td align="center">0.025</td><td align="center">0.795</td><td align="center">0.410</td><td align="center">0.040</td><td align="center">0.880</td><td align="center">0.630</td></tr>
<tr><td>10-shots</td><td>GPT-5.2</td><td align="center">0.175</td><td align="center">0.718</td><td align="center">0.465</td><td align="center">0.210</td><td align="center">0.742</td><td align="center">0.580</td></tr>
<tr><td>Skilled</td><td>GPT-5.2</td><td align="center">0.190</td><td align="center">0.688</td><td align="center">0.430</td><td align="center">0.180</td><td align="center">0.766</td><td align="center">0.600</td></tr>
<tr><td>ReAct</td><td>DeepSeek-V3</td><td align="center">0.035</td><td align="center">0.752</td><td align="center">0.370</td><td align="center">0.010</td><td align="center">0.816</td><td align="center">0.390</td></tr>
<tr><td>ReAct</td><td>Qwen3-Coder-480B</td><td align="center">0.025</td><td align="center">0.793</td><td align="center">0.425</td><td align="center">0.010</td><td align="center">0.881</td><td align="center">0.605</td></tr>
<tr><td>ReAct</td><td>GPT-5.2</td><td align="center"><b>0.000</b></td><td align="center">0.835</td><td align="center">0.480</td><td align="center">0.010</td><td align="center">0.921</td><td align="center">0.700</td></tr>
<tr><td>ReAct + Image</td><td>GPT-5.2</td><td align="center">0.025</td><td align="center">0.822</td><td align="center">0.485</td><td align="center">0.005</td><td align="center">0.916</td><td align="center">0.695</td></tr>
<tr><td>10-shots</td><td>Claude-4.6-Sonnet</td><td align="center">0.155</td><td align="center">0.744</td><td align="center">0.510</td><td align="center">0.110</td><td align="center">0.835</td><td align="center">0.645</td></tr>
<tr><td>Skilled</td><td>Claude-4.6-Sonnet</td><td align="center">0.185</td><td align="center">0.727</td><td align="center">0.505</td><td align="center">0.130</td><td align="center">0.810</td><td align="center">0.640</td></tr>
<tr><td>ReAct</td><td>Claude-4.6-Sonnet</td><td align="center"><b>0.000</b></td><td align="center">0.874</td><td align="center">0.580</td><td align="center"><b>0.000</b></td><td align="center">0.929</td><td align="center">0.715</td></tr>
<tr><td colspan="8"><b><i>Test-based baselines (ours)</i></b></td></tr>
<tr><td>CADTests</td><td>GPT-5.2</td><td align="center">0.020</td><td align="center">0.824</td><td align="center">0.500</td><td align="center">0.020</td><td align="center">0.922</td><td align="center">0.720</td></tr>
<tr><td>CADTests + Log</td><td>GPT-5.2</td><td align="center">0.015</td><td align="center">0.852</td><td align="center">0.515</td><td align="center">0.020</td><td align="center">0.921</td><td align="center">0.700</td></tr>
<tr><td>CADTests</td><td>Claude-4.6-Sonnet</td><td align="center">0.005</td><td align="center">0.882</td><td align="center">0.590</td><td align="center"><b>0.000</b></td><td align="center">0.953</td><td align="center">0.765</td></tr>
<tr><td>CADTests + Log</td><td>Claude-4.6-Sonnet</td><td align="center"><b>0.000</b></td><td align="center"><b>0.897</b></td><td align="center"><b>0.625</b></td><td align="center"><b>0.000</b></td><td align="center"><b>0.962</b></td><td align="center"><b>0.810</b></td></tr>
</tbody>
</table>

Best result in each column in bold.

## Usage

To evaluate a Text-to-CAD method with CADTestBench, load the benchmark prompts from Hugging Face ([`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench)), then produce your method’s outputs in the directory layout described below.

### Method Result layout (generated models)

Pass a **method run root** as the positional `BASELINE_DIR`. Under it, each benchmark sample id is a folder:

```
{BASELINE_DIR}/
└── generated_models/
    └── {sample_id}/
        └── gpt_generated.py      # default; other names via metric kwargs
```

**Convention in this repo’s baselines:** implement geometry in **`create_cad()`** (returns the model, usually `cq.Workplane`), then assign **`final_result`** at module scope so the runner can load it:

```python
import cadquery as cq

def create_cad() -> cq.Workplane:
    result = cq.Workplane("XY").circle(10).extrude(20)
    return result

final_result = create_cad()
```

### Evaluation

- **Partition** — **`--partition` is required:** `abstract` or `detailed`.

```bash
cadtestbench evaluate path/to/method --partition abstract
```

More flags: `--limit`, `--sample-ids`, `--dataset`, `--run-label`, `--eval-root`, `--sample-timeout`, `--sample-max-memory-mb` — see `cadtestbench evaluate --help`.

- **Per-sample limits** — each sample (model + cadtests) runs in a forked child process with a 20 s time limit and a 2048 MB memory limit (resident memory, checked once a second). A sample that exceeds a limit, for example an OpenCascade operation that never returns, or whose process dies without a result, is scored as invalid with all its cadtests failed, the same as a model that raises an error. Set either flag to `0` to disable that limit; with both at `0`, or on platforms without `fork` (Windows), samples run in-process without limits.

```bash
cadtestbench evaluate path/to/method --partition detailed --limit 10
```

## Evaluation output

Each run is written under `eval_root` (default `{project_root}/eval`) in a timestamped folder:

```
{eval_root}/
└── {YYYYMMDD_HHMMSS}_…_{partition}/
    ├── config.json                 # resolved run configuration
    ├── evaluation_summary.json     # aggregate metrics and timing
    └── samples/
        └── {sample_id}/
            ├── summary.json          # per-sample metrics and metadata
            ├── generated.stl         # mesh from the generated model
            └── code_with_cadtests.py # optional replay bundle (debug)
```

Inspect runs in **[CADTestBench Viewer](https://cadtestbench-viewer.vercel.app/)** by dragging the timestamped folder (`{YYYYMMDD_HHMMSS}_…_{partition}/`, the one that contains `config.json`, `evaluation_summary.json`, and `samples/`) into the page.


## The `cadtest` metrics

For each sample, the generated model is run and each of the sample's cadtests is checked against the resulting CadQuery object in memory, not against the exported mesh. Each split reports three metrics:

- **IR — invalid ratio (lower is better).** The share of samples whose model fails to run: it raises an error, produces no model, or exceeds the per-sample time or memory limit. All cadtests of such a sample count as failed.
- **RS — requirement score (higher is better).** Cadtests are grouped by the requirement of the prompt they check, and a requirement is met only if all of its cadtests pass. A sample scores the fraction of its requirements that are met; RS is the average over all samples, with a sample whose model fails to run scoring 0.
- **PR — pass rate (higher is better).** The share of samples that pass every one of their cadtests.

## License

MIT — see [`LICENSE`](LICENSE).

## Citation

If you find this work useful for your research, please cite our paper:

```
@article{mallis2026cadtests,
  title={Text-to-CAD Evaluation with CADTests},
  author={Dimitrios Mallis and Marco Wang and Ahmet Serdar Karadeniz and Elisa Ricci and Anis Kacem and Djamila Aouada},
  journal={arXiv preprint arXiv:2605.07807},
  year={2026}
}
```
