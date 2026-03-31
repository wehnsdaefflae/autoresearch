# Autoresearch Template

A framework for autonomous research using Claude Code. An AI agent iterates on your code: modify, run, evaluate, keep or revert, repeat. Works for any domain where you can express a research goal as a measurable metric.

Inspired by [Karpathy's autoresearch](https://github.com/karpathy/autoresearch) and the [claudini](https://github.com/romovpa/claudini) project.

## How it Works

1. You define your **research code** (e.g., `src/model.py`) and **evaluation setup** (e.g., `src/environments.py`)
2. You write **research instructions** (`docs/program.md`) and **experiment runner** (`scripts/run_experiment.py`)
3. The autoresearch loop (`run_autoresearch.sh`) launches Claude Code to autonomously:
   - Read past experiment results
   - Hypothesize and implement a change
   - Run the experiment
   - Keep improvements, revert regressions
   - Log insights for future iterations

## Quick Start

```bash
# 1. Clone and set up
git clone <this-repo> my-research
cd my-research
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Customize for your project
#    - Edit src/model.py with your model
#    - Edit src/environments.py with your environment
#    - Edit scripts/run_experiment.py with your evaluation
#    - Edit docs/program.md with your research instructions
#    - Edit autoresearch.conf with your file paths
#    - Edit project_config.py with your metrics

# 3. Run a manual experiment to verify
.venv/bin/python scripts/run_experiment.py --steps 10000 --tag "test"

# 4. Start autonomous research
./run_autoresearch.sh           # unlimited, Ctrl+C to stop
./run_autoresearch.sh 20        # run 20 experiments
./run_autoresearch.sh 50 5.00   # 50 experiments, max $5 each
```

## Project Structure

```
src/                         Model and evaluation code
  model.py                   YOUR MODEL — the file the agent modifies
  environments.py            Your environment(s) — fixed
  evaluate.py                Generic simulation loop — fixed
  report.py                  HTML report generator — fixed

scripts/                     Runner scripts — fixed
  run_experiment.py          Your experiment runner (customize this)
  summarize_experiments.py   Generates experiment summary from logs

docs/                        Documentation
  program.md                 Research instructions for the agent
  agent_prompt.md            Prompt template for the autoresearch agent

run_autoresearch.sh          Main entry point: autonomous research loop
autoresearch.conf            Loop configuration (timeouts, file paths, etc.)
project_config.py            Metric definitions for summarizer and reports

output/                      Auto-generated (gitignored)
  experiment_log.jsonl       Experiment metrics and decisions
  experiment_summary.md      Condensed summary for the agent
  report.html                Interactive HTML report
  reports/                   Individual experiment pages
  results.tsv                Raw metrics log
```

## Configuration

### `autoresearch.conf`
Shell-level config: which files the agent can modify, timeouts, protected files.

### `project_config.py`
Python-level config: metric names, report columns, primary metric for ranking.

### `docs/agent_prompt.md`
The prompt sent to Claude at each iteration. Tells it to read program.md, run one experiment, keep/revert, and log results.

### `docs/program.md`
Your research instructions: goals, constraints, architecture, experiment protocol, and research directions. This is what guides the agent's decisions.

## Design Principles

- **One mutable file** (or a small set) — the agent only modifies code you designate
- **Fixed evaluation** — the harness, metrics, and reporting don't change during research
- **Git as truth** — every experiment is a commit; keep/revert is visible in git history
- **Metrics auto-logged** — the agent doesn't need to remember to log numbers
- **Decisions from git** — the summarizer detects keep/revert from commit messages

## References

- [Karpathy's autoresearch](https://github.com/karpathy/autoresearch) — the original pattern
- [Claudini](https://github.com/romovpa/claudini) — autonomous adversarial attack research with Claude Code
