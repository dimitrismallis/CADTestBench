# Regenerate the CADTestBench baselines

This folder holds the code that produced the text-only baselines of the CADTestBench paper: 10-shots, Skilled, ReAct, CADTests and CADTests + Log. It uses the paper's system prompts, skill files and run settings, reads the prompts from the CADTestBench dataset, and writes the same layout as [`results/paper_baselines/`](../../results/paper_baselines), so the output goes straight into `cadtestbench evaluate`.

ReAct + Image and CadCodeVerify need an extra rendering setup and are not included.

## Install

From the repository root, this installs CADTestBench with the LLM libraries the baselines need:

```bash
pip install -e '.[baselines]'
```

Set the API key of each provider you use:

```bash
export OPENAI_API_KEY=...        # gpt-*
export ANTHROPIC_API_KEY=...     # claude-*
export NEBIUS_API_KEY=...        # models on Nebius, e.g. deepseek-ai/DeepSeek-V3-0324
```

## Run

```bash
# try 3 samples, then score them
cadtestbench-generate React gpt-5.2 --partition abstract --limit 3
cadtestbench evaluate runs/React/gpt-5.2/Abstract --partition abstract

# a full split, 4 samples at a time
cadtestbench-generate CADTests claude-sonnet-4-6 --partition detailed --workers 4
```

Methods are `10-shots`, `Skilled`, `React`, `CADTests` and `CADTests_Log`. The model is any name the provider accepts; the provider is taken from the name (`gpt-*`: OpenAI, `claude-*`: Anthropic, `org/model`: Nebius), or set with `--provider`.

The models of the paper table:

| Paper planner | Model |
|---|---|
| GPT-5.2 | `gpt-5.2` |
| Claude-4.6-Sonnet | `claude-sonnet-4-6` |
| DeepSeek-V3 | `deepseek-ai/DeepSeek-V3-0324` |
| Qwen3-Coder-480B | `Qwen/Qwen3-Coder-480B-A35B-Instruct` |

Defaults: temperature 0, 4 ReAct steps (`--max-iterations`), and no limit on reply length beyond the model's own (`--max-tokens`). Each run of the generated code may take up to 60 seconds for single-shot methods and 120 seconds for ReAct methods.

### Stopping and resuming

Rerunning a command continues where it stopped. Ctrl-C stops a run; samples in progress are not recorded and are redone next time.

Each sample ends in one of three ways, recorded in its `generation.json`:

- `success`: the model's final code ran and produced a model.
- `failed`: the model's code did not work. For ReAct methods the last attempt is kept as `gpt_generated.py`, as in `results/paper_baselines/`, so it is scored like any other answer. `--retry-failed` redoes these, but for a faithful reproduction leave them as they are.
- `error`: the API call failed, for example after repeated rate limits. These are redone by running the same command again. A rejected API key or unknown model stops the whole run.

## Output

```
runs/<method>/<model>/<Abstract|Detailed>/
  config.json                 # settings, dataset, package versions
  generation_summary.json     # outcomes, token totals, model versions the API reported
  generated_models/<sample_id>/
    gpt_generated.py          # the code that is evaluated
    prompt.txt
    generation.json           # outcome, error, time, tokens
    trace.json                # raw model replies, per-call tokens and stop reason
    react_attempt_<n>.py      # each attempt (ReAct methods)
```

## Code

```
src/baselines/
  methods/            # one file per method: its system prompt and what the model is told
    ten_shots.py      #   10-shots
    skilled.py        #   Skilled
    react.py          #   ReAct
    cadtests.py       #   CADTests
    cadtests_log.py   #   CADTests + Log
  single_shot.py      # shared: one call, then run the code
  react_loop.py       # shared: the Thought / Action / Observation loop
  runner.py           # loop over samples, output layout, resuming
  llm.py              # chat models, retries, token usage
  execution.py        # running the generated code
  common.py           # result type, file names, skill files
  cli.py              # the cadtestbench-generate command
  skills/             # cadquery_skills.md, assert_skill.md
```

## Differences from the paper runs

- **LLM outputs vary between calls,** so regenerated scores will be close to the paper table but not identical.
- **Prompts come from the current dataset version.** The paper used v1.0, in which three detailed prompts are worded differently.
- **Reply length is no longer capped.** The paper runs capped replies at different lengths: 2000 tokens for ReAct with GPT-5.2 and with Claude on the detailed split, 15000 for CADTests, 20000 for DeepSeek-V3 and Qwen3-Coder, and, by accident, 1024 for Claude's single-shot runs, where about 6% of replies were cut off. Now each model can reply up to its own maximum; `--max-tokens` sets a cap.
- **"10-shots" has 5 worked examples** in its system prompt, as in the paper runs.
- **The GPT-5.2 ReAct run on the abstract split** used an earlier version of the reply parsing. When a reply had both code and `TERMINATE`, it stopped; the current code runs the code.

## Safety

The generated code is executed on your machine with Python's `exec`. Run the baselines in a container or a sandbox.
