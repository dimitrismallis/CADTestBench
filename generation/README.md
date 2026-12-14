# Regenerate the CADTestBench baselines

This folder holds the code that produced the text-only baselines of the CADTestBench paper: 10-shots, Skilled, ReAct, CADTests and CADTests + Log. It uses the paper's system prompts, skill files and run settings, reads the prompts from the CADTestBench dataset, and writes the same layout as [`baselines/`](../baselines), so the output goes straight into `cadtestbench evaluate`.

ReAct + Image and CadCodeVerify need an extra rendering setup and are not included.

## Install

From the repository root, in the environment where you installed CADTestBench:

```bash
pip install -e . -e ./generation
```

Set the API key of each provider you use:

```bash
export OPENAI_API_KEY=...        # GPT-5.2
export ANTHROPIC_API_KEY=...     # Claude-4.6-Sonnet
export NEBIUS_API_KEY=...        # DeepSeek-V3, Qwen3-Coder-480B
```

## Run

```bash
# try 3 samples, then score them
cadtestbench-generate React GPT-5.2 --partition abstract --limit 3
cadtestbench evaluate runs/React/GPT-5.2/Abstract --partition abstract

# a full split, 4 samples at a time
cadtestbench-generate CADTests Claude-4.6-Sonnet --partition detailed --workers 4

# the paper runs and their settings
cadtestbench-generate --list
```

Methods are `10-shots`, `Skilled`, `React`, `CADTests` and `CADTests_Log`. Planners are named as in the paper table. To try another model, give any planner name with `--provider` (`openai`, `claude` or `nebius`) and `--model`.

### Stopping and resuming

Rerunning a command continues where it stopped. Ctrl-C stops a run; samples in progress are not recorded and are redone next time.

Each sample ends in one of three ways, recorded in its `generation.json`:

- `success`: the model's final code ran and produced a model.
- `failed`: the model's code did not work. For ReAct methods the last attempt is kept as `gpt_generated.py`, as in `baselines/`, so it is scored like any other answer. `--retry-failed` redoes these, but for a faithful reproduction leave them as they are.
- `error`: the API call failed, for example after repeated rate limits. These are redone by running the same command again. A rejected API key or unknown model stops the whole run.

## Output

```
runs/<method>/<planner>/<Abstract|Detailed>/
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
src/cadtestbench_generation/
  methods/            # one file per method: its system prompt and what the model is told
    ten_shots.py      #   10-shots
    skilled.py        #   Skilled
    react.py          #   ReAct
    cadtests.py       #   CADTests
    cadtests_log.py   #   CADTests + Log
  single_shot.py      # shared: one call, then run the code
  react_loop.py       # shared: the Thought / Action / Observation loop
  paper_runs.py       # models and settings of each paper run
  runner.py           # loop over samples, output layout, resuming
  llm.py              # chat models, retries, token usage
  execution.py        # running the generated code
  skills/             # cadquery_skills.md, assert_skill.md
```

## Differences from the paper runs

- **LLM outputs vary between calls,** so regenerated scores will be close to the paper table but not identical.
- **Prompts come from the current dataset version.** The paper used v1.0, in which three detailed prompts are worded differently.
- **Claude's single-shot replies are no longer capped at 1024 tokens.** The paper's 10-shots and Skilled runs with Claude set no limit, and the LangChain version of the time then capped replies at 1024 tokens; about 6% of them were cut off. They now run with 15000, as the CADTests runs did. Add `--max-tokens 1024` to reproduce the paper's runs. GPT-5.2's single-shot runs had no cap and still have none.
- **"10-shots" has 5 worked examples** in its system prompt, as in the paper runs.
- **The GPT-5.2 ReAct run on the abstract split** used an earlier version of the reply parsing. When a reply had both code and `TERMINATE`, it stopped; the current code runs the code.
- **No config was saved for the DeepSeek-V3 abstract run;** it uses the detailed run's settings.

## Safety

The generated code is executed on your machine with Python's `exec`. Run the baselines in a container or a sandbox.

## Tests

```bash
pip install -e './generation[dev]'
pytest generation/tests
```

The tests use a scripted model instead of an API, so they need no keys.
