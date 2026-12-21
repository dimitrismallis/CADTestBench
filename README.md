<div align="center">

# Text-to-CAD Evaluation with CADTests

**NeurIPS 2026 · Evaluations & Datasets Track**

[Dimitrios Mallis](https://dimitrismallis.github.io/)<sup>1</sup>, [Marco Wang](https://marcowang.tech/)<sup>1</sup>, [Ahmet Serdar Karadeniz](https://askaradeniz.github.io/)<sup>1</sup>, [Elisa Ricci](https://eliricci.eu/)<sup>2,3</sup>, [Anis Kacem](https://www.uni.lu/en/person/NTAwMzU1NDVfX0FuaXMgS0FDRU0=/)<sup>1</sup>, [Djamila Aouada](https://www.uni.lu/snt-en/people/djamila-aouada/)<sup>1</sup>

<sup>1</sup>SnT, University of Luxembourg &nbsp;&nbsp; <sup>2</sup>University of Trento &nbsp;&nbsp; <sup>3</sup>Fondazione Bruno Kessler

[![Project Page](https://img.shields.io/badge/Project-Page-1f6feb)](https://dimitrismallis.github.io/cadtests/)
[![arXiv](https://img.shields.io/badge/arXiv-2605.07807-b31b1b)](https://arxiv.org/abs/2605.07807)
[![Hugging Face Dataset](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Dataset-ffd21e)](https://huggingface.co/datasets/dimitrismallis/CADTestBench)
[![OpenReview](https://img.shields.io/badge/OpenReview-NeurIPS%202026-8c1b13)](https://openreview.net/forum?id=LITtdZUzkt)
[![Demo](https://img.shields.io/badge/Demo-Viewer-2ea44f)](https://cadtestbench-viewer.vercel.app/)
[![Poster](https://img.shields.io/badge/Poster-PDF-6e7781)](https://dimitrismallis.github.io/assets/pdf/CADTestsPoster.pdf)
[![Slides](https://img.shields.io/badge/Slides-PDF-6e7781)](https://neurips.cc/media/neurips-2026/Slides/139514.pdf)

</div>

This repository contains CADTestBench, the first test-based benchmark for Text-to-CAD, and the code to evaluate any Text-to-CAD method on it. The benchmark data is loaded from Hugging Face by default ([`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench)).

## News

- **[Dec 2026]** We release the CADTests generation code: `cadtestbench generate_cadtests` writes CADTests for reference CAD programs from their prompt and mutations, with the paper's prompts and settings. See [Generate CADTests](#generate-cadtests).
- **[Dec 2026]** We release the mutation generation code: `cadtestbench generate_mutations` asks an LLM for mutations of reference CAD programs, the first step of writing CADTests. See [Generate Mutations](#generate-mutations).
- **[Dec 2026]** Dataset **v1.2** fixes detailed tests in 6 samples that did not match their prompts, reported in [issue #6](https://github.com/dimitrismallis/CADTestBench/issues/6). `cadtestbench evaluate` now uses v1.2, and the [Paper Baselines](#paper-baselines) table is re-scored on it. See [Versions](#versions).
- **[Dec 2026]** We release the code that generated the text-only baselines: `cadtestbench generate_baselines` reruns 5-shots, Skilled, ReAct, CADTests and CADTests + Log with any model. See [Regenerate the baselines](#regenerate-the-baselines).
- **[Dec 2026]** Dataset **v1.1** fixes 3 abstract tests and 3 detailed prompts reported in [issue #2](https://github.com/dimitrismallis/CADTestBench/issues/2). `cadtestbench evaluate` now uses v1.1, and the [Paper Baselines](#paper-baselines) table is re-scored on it. See [Versions](#versions).
- **[Dec 2026]** We release the generated models of all code-generating baselines in the paper, with a script that evaluates them all. See [Paper Baselines](#paper-baselines).

## Contents

- [CADTestBench](#cadtestbench)
  - [Why test-based evaluation?](#why-test-based-evaluation)
  - [What's in the benchmark](#whats-in-the-benchmark)
  - [The `cadtest` metrics](#the-cadtest-metrics)
  - [Versions](#versions)
- [Installation](#installation)
- [Quick Start in Browser](#quick-start-in-browser)
- [Evaluate your Text-to-CAD method with CADTestBench](#evaluate-your-text-to-cad-method-with-cadtestbench)
  - [Program format](#program-format)
  - [Generated models layout](#generated-models-layout)
  - [Run the evaluation](#run-the-evaluation)
  - [Evaluation output](#evaluation-output)
- [Paper Baselines](#paper-baselines)
  - [Regenerate the baselines](#regenerate-the-baselines)
- [Generate Mutations](#generate-mutations)
- [Generate CADTests](#generate-cadtests)
- [License](#license)
- [Citation](#citation)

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

### The `cadtest` metrics

For each sample, the generated model is run and each of the sample's cadtests is checked against the resulting CadQuery object in memory, not against the exported mesh. Each split reports three metrics:

- **IR — invalid ratio (lower is better).** The share of samples whose model fails to run: it raises an error, produces no model, or exceeds the per-sample time or memory limit. All cadtests of such a sample count as failed.
- **RS — requirement score (higher is better).** Cadtests are grouped by the requirement of the prompt they check, and a requirement is met only if all of its cadtests pass. A sample scores the fraction of its requirements that are met; RS is the average over all samples, with a sample whose model fails to run scoring 0.
- **PR — pass rate (higher is better).** The share of samples that pass every one of their cadtests.

### Versions

Each version is a tag with the same name on this repository and on the [Hugging Face dataset](https://huggingface.co/datasets/dimitrismallis/CADTestBench). Later fixes to tests or prompts get a new version; earlier versions stay available under their tags.

| Version | Code | Dataset | Notes |
|---|---|---|---|
| **v1.2** | [`v1.2`](https://github.com/dimitrismallis/CADTestBench/tree/v1.2) | [`v1.2`](https://huggingface.co/datasets/dimitrismallis/CADTestBench/tree/v1.2) | Fixes detailed tests in 6 samples that did not match their prompts, reported in [issue #6](https://github.com/dimitrismallis/CADTestBench/issues/6). The [changelog](https://huggingface.co/datasets/dimitrismallis/CADTestBench/blob/main/CHANGELOG.md) lists every change. |
| **v1.1** | [`v1.1`](https://github.com/dimitrismallis/CADTestBench/tree/v1.1) | [`v1.1`](https://huggingface.co/datasets/dimitrismallis/CADTestBench/tree/v1.1) | Fixes 3 abstract tests and 3 detailed prompts reported in [issue #2](https://github.com/dimitrismallis/CADTestBench/issues/2), and the tests of those prompts. The [changelog](https://huggingface.co/datasets/dimitrismallis/CADTestBench/blob/main/CHANGELOG.md) lists every change. |
| **v1.0** | [`v1.0`](https://github.com/dimitrismallis/CADTestBench/tree/v1.0) | [`v1.0`](https://huggingface.co/datasets/dimitrismallis/CADTestBench/tree/v1.0) | The version reported in the paper. |

`cadtestbench evaluate` uses the latest version, currently v1.2, and so does the code at an earlier tag. To load a specific version, pass its tag as `revision` to `load_dataset`. To evaluate on a specific version, pass its tag with `--revision`. For example, on v1.0:

```bash
cadtestbench evaluate results/paper_baselines/React/GPT-5.2/Abstract --partition abstract --revision v1.0
```

## Installation

Use a **dedicated virtual environment** for this repo, so that the pinned CadQuery and its dependencies don't conflict with packages from your other projects.

Requires **Python 3.11+**. From the repository root:

```bash
python3 -m venv cadtestenv
source cadtestenv/bin/activate 
pip install --upgrade pip setuptools wheel
pip install -e . --timeout 120 --retries 10
```

CadQuery is pinned to **`cadquery==2.8.0`** with **`cadquery-ocp==7.9.3.1.1`**. Scores depend on the OpenCascade version: other releases build a few models differently, which changes some baselines' scores by a sample or two. **`pyparsing==3.3.3`** is pinned as well: CadQuery reads selector strings such as `"|Z and not >X"` with it, and `pyparsing` 3.3.4 rejects some of them. Install into a fresh environment so these exact versions are used.


## Quick Start in Browser

Open **[CADTestBench Viewer](https://cadtestbench-viewer.vercel.app/)** for four paper baselines (GPT-5.2 and Claude 4.6 Sonnet, abstract and detailed splits) with **preloaded** cadtest results. Browse directly in the browser.

[![CADTestBench Viewer — paper baselines and per-sample cadtests](assets/CADTestBenchViewer.png)](https://cadtestbench-viewer.vercel.app/)

## Evaluate your Text-to-CAD method with CADTestBench

A Text-to-CAD method takes a text prompt and returns a CAD model. To evaluate yours, run it on every benchmark prompt, save each result as a CadQuery program, and score the programs with `cadtestbench evaluate`:

1. **Get the prompts.** Load the benchmark from Hugging Face ([`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench)). Each sample has an *abstract* and a *detailed* prompt, and the two splits are evaluated separately.
2. **Generate a program per prompt.** Give each prompt to your method and save the CadQuery program it returns as `model.py`, in the [format](#program-format) and [layout](#generated-models-layout) below.
3. **Score the programs.** See [Run the evaluation](#run-the-evaluation).

### Program format

Each `model.py` must store the finished CadQuery model in a top-level variable named **`final_result`**. The evaluator runs the file and tests that variable.

Your method can write programs in this format directly, or you can convert its output to it. The [paper baselines](src/baselines/methods) write it directly. They are prompted to produce programs like this:

```python
import cadquery as cq

def create_cad() -> cq.Workplane:
    # ... model code goes here ...
    return result  # the finished CadQuery model

final_result = create_cad()
```

### Generated models layout

Pass a **method run root** as the positional `BASELINE_DIR`. Under it, each benchmark sample id is a folder:

```
{BASELINE_DIR}/
└── generated_models/
    └── {sample_id}/
        └── model.py      # default; other names via metric kwargs
```

Folders from earlier versions, with `gpt_generated.py` instead, are still read.

### Run the evaluation

- **Partition** — **`--partition` is required:** `abstract` or `detailed`.

```bash
cadtestbench evaluate path/to/method --partition abstract
```

More flags: `--limit`, `--sample-ids`, `--dataset`, `--revision`, `--run-label`, `--eval-root`, `--sample-timeout`, `--sample-max-memory-mb` — see `cadtestbench evaluate --help`.

- **Per-sample limits** — each sample (model + cadtests) runs in a forked child process with a 20 s time limit and a 2048 MB memory limit (resident memory, checked once a second). A sample that exceeds a limit, for example an OpenCascade operation that never returns, or whose process dies without a result, is scored as invalid with all its cadtests failed, the same as a model that raises an error. Set either flag to `0` to disable that limit; with both at `0`, or on platforms without `fork` (Windows), samples run in-process without limits.

```bash
cadtestbench evaluate path/to/method --partition detailed --limit 10
```

### Evaluation output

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

## Paper Baselines

[`results/paper_baselines/`](results/paper_baselines) holds the generated models of every code-generating baseline in the paper: for each sample, the prompt (`prompt.txt`) and the generated CadQuery code (`model.py`), under `results/paper_baselines/{method}/{planner}/{split}/generated_models/{sample_id}/`.

```bash
# one baseline, one split
cadtestbench evaluate results/paper_baselines/React/GPT-5.2/Abstract --partition abstract

# every baseline, both splits; prints the table below
python scripts/run_all_baselines.py
```

<table>
<thead>
<tr><th rowspan="2" align="left">Method</th><th rowspan="2" align="left">Planner</th><th colspan="3">Detailed</th><th colspan="3">Abstract</th></tr>
<tr><th>IR ↓</th><th>RS ↑</th><th>PR ↑</th><th>IR ↓</th><th>RS ↑</th><th>PR ↑</th></tr>
</thead>
<tbody>
<tr><td colspan="8"><b><i>Train-free baselines</i></b></td></tr>
<tr><td>CadCodeVerify</td><td>GPT-4.1</td><td align="center">0.025</td><td align="center">0.798</td><td align="center">0.425</td><td align="center">0.040</td><td align="center">0.880</td><td align="center">0.635</td></tr>
<tr><td>5-shots</td><td>GPT-5.2</td><td align="center">0.175</td><td align="center">0.724</td><td align="center">0.490</td><td align="center">0.210</td><td align="center">0.743</td><td align="center">0.585</td></tr>
<tr><td>Skilled</td><td>GPT-5.2</td><td align="center">0.190</td><td align="center">0.694</td><td align="center">0.455</td><td align="center">0.180</td><td align="center">0.767</td><td align="center">0.605</td></tr>
<tr><td>ReAct</td><td>DeepSeek-V3</td><td align="center">0.035</td><td align="center">0.753</td><td align="center">0.375</td><td align="center">0.010</td><td align="center">0.817</td><td align="center">0.395</td></tr>
<tr><td>ReAct</td><td>Qwen3-Coder-480B</td><td align="center">0.025</td><td align="center">0.797</td><td align="center">0.445</td><td align="center">0.010</td><td align="center">0.882</td><td align="center">0.610</td></tr>
<tr><td>ReAct</td><td>GPT-5.2</td><td align="center"><b>0.000</b></td><td align="center">0.839</td><td align="center">0.500</td><td align="center">0.010</td><td align="center">0.922</td><td align="center">0.705</td></tr>
<tr><td>ReAct + Image</td><td>GPT-5.2</td><td align="center">0.025</td><td align="center">0.828</td><td align="center">0.515</td><td align="center">0.005</td><td align="center">0.917</td><td align="center">0.700</td></tr>
<tr><td>5-shots</td><td>Claude-4.6-Sonnet</td><td align="center">0.155</td><td align="center">0.750</td><td align="center">0.535</td><td align="center">0.110</td><td align="center">0.836</td><td align="center">0.655</td></tr>
<tr><td>Skilled</td><td>Claude-4.6-Sonnet</td><td align="center">0.185</td><td align="center">0.732</td><td align="center">0.525</td><td align="center">0.130</td><td align="center">0.810</td><td align="center">0.645</td></tr>
<tr><td>ReAct</td><td>Claude-4.6-Sonnet</td><td align="center"><b>0.000</b></td><td align="center">0.880</td><td align="center">0.605</td><td align="center"><b>0.000</b></td><td align="center">0.929</td><td align="center">0.720</td></tr>
<tr><td colspan="8"><b><i>Test-based baselines (ours)</i></b></td></tr>
<tr><td>CADTests</td><td>GPT-5.2</td><td align="center">0.020</td><td align="center">0.831</td><td align="center">0.530</td><td align="center">0.020</td><td align="center">0.923</td><td align="center">0.725</td></tr>
<tr><td>CADTests + Log</td><td>GPT-5.2</td><td align="center">0.015</td><td align="center">0.859</td><td align="center">0.545</td><td align="center">0.020</td><td align="center">0.922</td><td align="center">0.705</td></tr>
<tr><td>CADTests</td><td>Claude-4.6-Sonnet</td><td align="center">0.005</td><td align="center">0.888</td><td align="center">0.620</td><td align="center"><b>0.000</b></td><td align="center">0.954</td><td align="center">0.775</td></tr>
<tr><td>CADTests + Log</td><td>Claude-4.6-Sonnet</td><td align="center"><b>0.000</b></td><td align="center"><b>0.904</b></td><td align="center"><b>0.655</b></td><td align="center"><b>0.000</b></td><td align="center"><b>0.964</b></td><td align="center"><b>0.825</b></td></tr>
</tbody>
</table>

Best result in each column in bold. IR, RS and PR are defined in [The `cadtest` metrics](#the-cadtest-metrics).

Scores are on dataset v1.2, the latest version.

<details>
<summary><b>Paper version (dataset v1.0)</b></summary>

The table reported in the paper, scored on dataset [`v1.0`](https://huggingface.co/datasets/dimitrismallis/CADTestBench/tree/v1.0). The current code gives the same scores on v1.0. To reproduce them, evaluate every baseline on v1.0:

```bash
python scripts/run_all_baselines.py --revision v1.0
```

<table>
<thead>
<tr><th rowspan="2" align="left">Method</th><th rowspan="2" align="left">Planner</th><th colspan="3">Detailed</th><th colspan="3">Abstract</th></tr>
<tr><th>IR ↓</th><th>RS ↑</th><th>PR ↑</th><th>IR ↓</th><th>RS ↑</th><th>PR ↑</th></tr>
</thead>
<tbody>
<tr><td colspan="8"><b><i>Train-free baselines</i></b></td></tr>
<tr><td>CadCodeVerify</td><td>GPT-4.1</td><td align="center">0.025</td><td align="center">0.795</td><td align="center">0.410</td><td align="center">0.040</td><td align="center">0.880</td><td align="center">0.630</td></tr>
<tr><td>5-shots</td><td>GPT-5.2</td><td align="center">0.175</td><td align="center">0.718</td><td align="center">0.465</td><td align="center">0.210</td><td align="center">0.742</td><td align="center">0.580</td></tr>
<tr><td>Skilled</td><td>GPT-5.2</td><td align="center">0.190</td><td align="center">0.688</td><td align="center">0.430</td><td align="center">0.180</td><td align="center">0.766</td><td align="center">0.600</td></tr>
<tr><td>ReAct</td><td>DeepSeek-V3</td><td align="center">0.035</td><td align="center">0.752</td><td align="center">0.370</td><td align="center">0.010</td><td align="center">0.816</td><td align="center">0.390</td></tr>
<tr><td>ReAct</td><td>Qwen3-Coder-480B</td><td align="center">0.025</td><td align="center">0.793</td><td align="center">0.425</td><td align="center">0.010</td><td align="center">0.881</td><td align="center">0.605</td></tr>
<tr><td>ReAct</td><td>GPT-5.2</td><td align="center"><b>0.000</b></td><td align="center">0.835</td><td align="center">0.480</td><td align="center">0.010</td><td align="center">0.921</td><td align="center">0.700</td></tr>
<tr><td>ReAct + Image</td><td>GPT-5.2</td><td align="center">0.025</td><td align="center">0.822</td><td align="center">0.485</td><td align="center">0.005</td><td align="center">0.916</td><td align="center">0.695</td></tr>
<tr><td>5-shots</td><td>Claude-4.6-Sonnet</td><td align="center">0.155</td><td align="center">0.744</td><td align="center">0.510</td><td align="center">0.110</td><td align="center">0.835</td><td align="center">0.645</td></tr>
<tr><td>Skilled</td><td>Claude-4.6-Sonnet</td><td align="center">0.185</td><td align="center">0.727</td><td align="center">0.505</td><td align="center">0.130</td><td align="center">0.810</td><td align="center">0.640</td></tr>
<tr><td>ReAct</td><td>Claude-4.6-Sonnet</td><td align="center"><b>0.000</b></td><td align="center">0.874</td><td align="center">0.580</td><td align="center"><b>0.000</b></td><td align="center">0.929</td><td align="center">0.715</td></tr>
<tr><td colspan="8"><b><i>Test-based baselines (ours)</i></b></td></tr>
<tr><td>CADTests</td><td>GPT-5.2</td><td align="center">0.020</td><td align="center">0.824</td><td align="center">0.500</td><td align="center">0.020</td><td align="center">0.922</td><td align="center">0.720</td></tr>
<tr><td>CADTests + Log</td><td>GPT-5.2</td><td align="center">0.015</td><td align="center">0.852</td><td align="center">0.515</td><td align="center">0.020</td><td align="center">0.921</td><td align="center">0.700</td></tr>
<tr><td>CADTests</td><td>Claude-4.6-Sonnet</td><td align="center">0.005</td><td align="center">0.882</td><td align="center">0.590</td><td align="center"><b>0.000</b></td><td align="center">0.953</td><td align="center">0.765</td></tr>
<tr><td>CADTests + Log</td><td>Claude-4.6-Sonnet</td><td align="center"><b>0.000</b></td><td align="center"><b>0.897</b></td><td align="center"><b>0.625</b></td><td align="center"><b>0.000</b></td><td align="center"><b>0.962</b></td><td align="center"><b>0.810</b></td></tr>
</tbody>
</table>

</details>

### Regenerate the baselines

`cadtestbench generate_baselines` reruns the baselines reported in the main paper. Its output has the same layout as `results/paper_baselines/`, so it goes straight into `cadtestbench evaluate`. ReAct + Image and CadCodeVerify need an extra rendering setup and will be included in a future release. The code is in [`src/baselines/`](src/baselines).

```bash
pip install -e '.[generation]'
cadtestbench generate_baselines METHOD --provider PROVIDER --model MODEL --partition {abstract,detailed}
```

- `METHOD`: `5-shots`, `Skilled`, `React`, `CADTests` or `CADTests_Log`.
- `PROVIDER`: `openai`, `anthropic` or `nebius`.
- `MODEL`: the model name as the provider gives it, from the provider's model list below.
- Output goes to `runs/<METHOD>/<MODEL>/<Abstract|Detailed>` unless you pass `--out`.

| `PROVIDER` | API key | Models |
|---|---|---|
| `openai` | `OPENAI_API_KEY` | [OpenAI models](https://developers.openai.com/api/docs/models) |
| `anthropic` | `ANTHROPIC_API_KEY` | [Claude models](https://platform.claude.com/docs/en/models/overview) |
| `nebius` | `NEBIUS_API_KEY` | [Nebius Token Factory models](https://docs.tokenfactory.nebius.com/ai-models-inference/overview#available-models) |

Nebius serves open-source models (DeepSeek, Qwen, Llama and others) through an API, so it is a quick way to try them without hosting them yourself.

The table used `gpt-5.2`, `claude-sonnet-4-6`, `deepseek-ai/DeepSeek-V3-0324` and `Qwen/Qwen3-Coder-480B-A35B-Instruct`.

```bash
# try 3 samples, then score them
export OPENAI_API_KEY=...
cadtestbench generate_baselines React --provider openai --model gpt-5.2 --partition abstract --limit 3
cadtestbench evaluate runs/React/gpt-5.2/Abstract --partition abstract

# a full split, 4 samples at a time
cadtestbench generate_baselines CADTests --provider anthropic --model claude-sonnet-4-6 --partition detailed --workers 4
```

## Generate Mutations

CADTests are written to pass on a reference model and fail on its *mutations*: variants that each break a requirement of the prompt. `cadtestbench generate_mutations` is the first step of building them: it asks an LLM for mutations of reference CadQuery programs. The second step is [Generate CADTests](#generate-cadtests). The code is in [`src/mutations/`](src/mutations).

```bash
pip install -e '.[generation]'
cadtestbench generate_mutations --provider PROVIDER --model MODEL
```

`PROVIDER` and `MODEL` work as in [Regenerate the baselines](#regenerate-the-baselines). The paper used `gpt-4.1` with the abstract prompts.

**Input.** By default, the reference programs of the paper: the ground truth of [CADPrompt](https://github.com/Kamel773/CAD_Code_Generation), downloaded once at a fixed commit into `~/.cache/cadtestbench/`, with the CADTestBench prompts (`--partition abstract` unless you pass `detailed`). `--cadprompt PATH` reads a local copy of CADPrompt instead. To mutate your own programs, pass `--input FILE.jsonl`, with one sample per line:

```json
{"sample_id": "bracket_01", "prompt": "An L-shaped bracket ...", "code": "import cadquery as cq\n\ndef create_cad() -> cq.Workplane:\n    ...\n    return result\n\nfinal_result = create_cad()\n"}
```

The code must define `create_cad()` and set `final_result = create_cad()`, as in [Program format](#program-format). Each program is run before any LLM call: one that fails, or builds no solid, is skipped, with the reason in its `generation.json`.

**Generation.** One LLM call returns 5 to 15 mutations, each with a description and the requirement it breaks. Every mutation is run; those that fail are sent back to the LLM to be fixed, for up to 3 rounds, and those that still fail are dropped.

**Output.** `runs/mutations/<MODEL>/generated_models/<sample_id>/mutations/` (or under `--out`) holds:

- `generated_mutations.json`: the kept mutations;
- `mutation_stls/`: the shape of each;
- `mutation_conversation_history.json`: the conversation with the LLM, fix rounds included.

```bash
# try 3 samples
export OPENAI_API_KEY=...
cadtestbench generate_mutations --provider openai --model gpt-4.1 --limit 3

# your own programs, 4 samples at a time
cadtestbench generate_mutations --provider anthropic --model claude-sonnet-4-6 --input my_programs.jsonl --workers 4
```

Running the same command again skips the samples already done. The mutations are LLM-written code that runs on your machine: use a container if that is a concern.

## Generate CADTests

`cadtestbench generate_cadtests` is the second step: it asks an LLM for CADTests of each reference program, keeps those that pass on the reference, and refines them until they catch the mutations. It uses the prompts and settings of the run behind the released tests. The code is in [`src/cadtests/`](src/cadtests).

```bash
pip install -e '.[generation]'
cadtestbench generate_cadtests --provider PROVIDER --model MODEL --mutations MUTATIONS_DIR
```

`PROVIDER` and `MODEL` work as in [Regenerate the baselines](#regenerate-the-baselines). The paper used `claude-sonnet-4-6`.

**Input.** The same options as [Generate Mutations](#generate-mutations): the paper's references by default, or `--input FILE.jsonl`. Use the same input for both steps, so that the sample ids match.

**Mutations.** Pass one of:

- `--mutations MUTATIONS_DIR`: the output folder of `generate_mutations`, the one that holds `generated_models/` (for example `runs/mutations/gpt-4.1`). A sample with no mutations file there fails before any LLM call; if no sample has one, the command stops.
- `--no-mutations`: write tests without mutations. Steps 3 and 4 below are skipped, so the tests kept are those of step 1 that pass on the reference.

**Generation.** For each sample:

1. The LLM reads the prompt (not the reference code) and writes tests, each a few lines of CadQuery ending in `check(condition, pass_msg, fail_msg)`.
2. The tests run on the reference and on 5 rotated and moved copies of it. With the abstract prompts the copies are also scaled, since those prompts give no sizes (`--scale-augmentations` / `--no-scale-augmentations` to choose).
3. The tests that pass on the reference run on each mutation and on 3 moved copies of it. A mutation is caught when any test fails on it.
4. For up to 4 rounds, the LLM sees the tests that fail on the reference or a copy, and the mutations no test catches, and adds, updates or deletes tests. The tests run again after each round.
5. The tests kept are those that pass on the reference after the last round.

**Output.** `runs/cadtests/<MODEL>/<Abstract|Detailed>/generated_models/<sample_id>/` holds the files below. With `--no-mutations` the model folder is `<MODEL>_no_mutations`; `--out` sets another folder.

- `generated_assertions.json`: the kept tests, each with an `assertion_id`, a description, the prompt text it checks and its code;
- `code_with_assertions_final.py`: the reference followed by the kept tests, ready to run;
- `results.json`: each test's result on the reference and its copies, and for each mutation, whether it was caught and by which tests;
- `conversation.json`: the conversation with the LLM, and what each refinement round changed.

The released benchmark adds a step that is not part of this command: each test was labelled with the requirement it checks and its type (`cadtest_type`, `requirement_id`). Later fixes to the tests are listed under [Versions](#versions).

**Examples.**

```bash
export ANTHROPIC_API_KEY=...

# 3 samples, with the mutations of the previous step
cadtestbench generate_cadtests --provider anthropic --model claude-sonnet-4-6 --mutations runs/mutations/gpt-4.1 --limit 3

# 3 samples, without mutations
cadtestbench generate_cadtests --provider anthropic --model claude-sonnet-4-6 --no-mutations --limit 3

# your own programs, 4 samples at a time
cadtestbench generate_cadtests --provider anthropic --model claude-sonnet-4-6 --mutations runs/mutations/claude-sonnet-4-6 --input my_programs.jsonl --workers 4
```

Running the same command again skips the samples already done. Like the mutations, the tests are LLM-written code that runs on your machine: use a container if that is a concern.

## License

MIT — see [`LICENSE`](LICENSE).

## Citation

If you find this work useful for your research, please cite our paper:

```bibtex
@inproceedings{mallis2026cadtests,
  title={Text-to-CAD Evaluation with CADTests},
  author={Dimitrios Mallis and Marco Wang and Ahmet Serdar Karadeniz and Elisa Ricci and Anis Kacem and Djamila Aouada},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS)},
  year={2026}
}
```
