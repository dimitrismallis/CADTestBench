# Text-to-CAD Evaluation with CADTests

### [Dimitrios Mallis](https://dimitrismallis.github.io/), [Marco Wang](https://marcowang.tech/), [Ahmet Serdar Karadeniz](https://askaradeniz.github.io/), [Elisa Ricci](https://eliricci.eu/), [Anis Kacem](https://www.uni.lu/en/person/NTAwMzU1NDVfX0FuaXMgS0FDRU0=/), [Djamila Aouada](https://www.uni.lu/snt-en/people/djamila-aouada/)

This repository contains the CADTestBench, the first test-based benchmark for Text-to-CAD, along with code for evaluating any Text-to-CAD method against CADTestBench and for computing dataset metrics.

CADTestBench is described on the paper:

> __Text-to-CAD Evaluation with CADTests__.

The benchmark data is loaded from Hugging Face by default ([`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench)).

## CADTestBench

**A test-based benchmark for Text-to-CAD evaluation.**

CADTestBench replaces geometric-similarity metrics (e.g., Chamfer Distance) with executable software tests that directly verify whether a generated CAD model satisfies the geometric and topological requirements of its prompt. Each prompt is paired with a suite of **CADTests** — Python predicates over the generated B-rep — and a model is correct only if it passes every test.


![CADTest Overview](assets/teaser_fig.png)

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

## Run Paper Baselines

The repo includes the generated models of every code-generating baseline in the paper's main results table, on both splits, under `baselines/{method}/{planner}/{split}`:

| Method | Planner | Folder |
|---|---|---|
| CadCodeVerify | GPT-4.1 | `baselines/CADCodeVerify/` |
| 10-shots | GPT-5.2 · Claude-4.6-Sonnet | `baselines/10-shots/{planner}/` |
| Skilled | GPT-5.2 · Claude-4.6-Sonnet | `baselines/Skilled/{planner}/` |
| ReAct | DeepSeek-V3 · Qwen3-Coder-480B · GPT-5.2 · Claude-4.6-Sonnet | `baselines/React/{planner}/` |
| ReAct + Image | GPT-5.2 | `baselines/React_Image/GPT-5.2/` |
| CADTests | GPT-5.2 · Claude-4.6-Sonnet | `baselines/CADTests/{planner}/` |
| CADTests + Log | GPT-5.2 · Claude-4.6-Sonnet | `baselines/CADTests_Log/{planner}/` |

Text2CAD is not included: it outputs STEP files rather than CadQuery code. For 13 samples (8 abstract, 5 detailed) CadCodeVerify produced no model; those folders hold only `prompt.txt` and are scored as invalid, as in the paper.

Evaluate any of them from the project root, after `pip install -e .`, for example:

```bash
cadtestbench evaluate baselines/React/GPT-5.2/Abstract --partition abstract
cadtestbench evaluate baselines/CADTests/Claude-4.6-Sonnet/Detailed --partition detailed
cadtestbench evaluate baselines/CADCodeVerify/Abstract --partition abstract
```

Each command loads prompts and cadtests from [`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench). Use `--limit N` for a short run.

### Expected results

Evaluating every baseline in `baselines/` with the pinned environment gives the results below. **IR** is the share of samples whose model fails to run (lower is better), **RS** the requirement score and **PR** the share of samples that pass all of their cadtests (both higher is better).

| Method | Planner | Detailed IR ↓ | Detailed RS ↑ | Detailed PR ↑ | Abstract IR ↓ | Abstract RS ↑ | Abstract PR ↑ |
|---|---|---|---|---|---|---|---|
| CadCodeVerify | GPT-4.1 | 0.025 | 0.795 | 0.410 | 0.040 | 0.880 | 0.630 |
| 10-shots | GPT-5.2 | 0.175 | 0.718 | 0.465 | 0.210 | 0.742 | 0.580 |
| Skilled | GPT-5.2 | 0.190 | 0.688 | 0.430 | 0.180 | 0.766 | 0.600 |
| ReAct | DeepSeek-V3 | 0.035 | 0.752 | 0.370 | 0.010 | 0.816 | 0.390 |
| ReAct | Qwen3-Coder-480B | 0.025 | 0.793 | 0.425 | 0.010 | 0.881 | 0.605 |
| ReAct | GPT-5.2 | 0.000 | 0.835 | 0.480 | 0.010 | 0.921 | 0.700 |
| ReAct + Image | GPT-5.2 | 0.025 | 0.822 | 0.485 | 0.005 | 0.916 | 0.695 |
| 10-shots | Claude-4.6-Sonnet | 0.155 | 0.744 | 0.510 | 0.110 | 0.835 | 0.645 |
| Skilled | Claude-4.6-Sonnet | 0.185 | 0.727 | 0.505 | 0.130 | 0.810 | 0.640 |
| ReAct | Claude-4.6-Sonnet | 0.000 | 0.874 | 0.580 | 0.000 | 0.929 | 0.715 |
| CADTests | GPT-5.2 | 0.020 | 0.824 | 0.500 | 0.020 | 0.922 | 0.720 |
| CADTests + Log | GPT-5.2 | 0.015 | 0.852 | 0.515 | 0.020 | 0.921 | 0.700 |
| CADTests | Claude-4.6-Sonnet | 0.005 | 0.882 | 0.590 | 0.000 | 0.953 | 0.765 |
| CADTests + Log | Claude-4.6-Sonnet | 0.000 | 0.897 | 0.625 | 0.000 | 0.962 | 0.810 |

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

For each sample, `cadtest`:

1. Loads the cadtest suite for the sample from the configured Hugging Face dataset.
2. Executes the generated model code.
3. Runs each cadtest against the live CadQuery object.
4. Combines results to compute reported metrics.


## Hugging Face

CADTestBench is loaded from **[dimitrismallis/CADTestBench](https://huggingface.co/datasets/dimitrismallis/CADTestBench)** by default.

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
