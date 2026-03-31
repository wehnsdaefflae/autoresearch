# Autoresearch Project

## Project Overview

<!-- CUSTOMIZE: describe your project -->
<!-- CUSTOMIZE: describe your project -->
An autonomous research loop iterates on the code to improve measurable outcomes.

## Commands

- **Run experiment**: `.venv/bin/python scripts/run_experiment.py --tag "description" [--steps N] [--seed S]`
- **Start autoresearch**: `./run_autoresearch.sh`

## Project Structure

- `src/model.py` — Model under research — **MODIFY**
- `src/environments.py` — Fixed environments (do not modify)
- `src/evaluate.py` — Fixed evaluation harness (do not modify)
- `src/report.py` — Report generator (do not modify)
- `scripts/run_experiment.py` — Experiment runner (do not modify)
- `scripts/summarize_experiments.py` — Experiment summarizer (do not modify)
- `run_autoresearch.sh` — Autonomous research loop (do not modify)
- `autoresearch.conf` — Loop configuration
- `project_config.py` — Metric and report configuration
- `docs/program.md` — Research instructions (read this first)
- `docs/agent_prompt.md` — Prompt for the autoresearch agent

## Key Metrics

<!-- CUSTOMIZE: list your metrics -->
- `prediction_accuracy` — PRIMARY
- `repr_growth_rate` — CONSTRAINT: must be 0.0 (converged)
- `total_representations` — INFORMATIONAL

## Current Results

See `output/experiment_summary.md` for up-to-date numbers.

## Python Environment

Always use `.venv/bin/python` to run scripts.
