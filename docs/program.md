# Research Program

## Goal

<!-- CUSTOMIZE: describe what you're trying to achieve -->
Improve the model in `src/model.py` so that prediction accuracy increases.

## Architecture

<!-- CUSTOMIZE: describe your model's structure -->
The model receives sensor observations and actions, and must predict the next observation.

## Current Status

See `output/experiment_summary.md` for current numbers.

## What Needs to Happen

<!-- CUSTOMIZE: list specific challenges and targets -->
1. Improve prediction accuracy
2. Ensure representations converge (growth rate = 0)

## Constraints

<!-- CUSTOMIZE: define what the agent must NOT do -->
- No arbitrary thresholds
- Must work across all environments

### Automatic Rejection Criteria

An experiment FAILS if:
<!-- CUSTOMIZE: list your rejection criteria -->
1. External lookup tables outside the model
2. Hardcoded environment-specific parameters

## Files you CAN modify

- `src/model.py` — the model under research

## Files you CANNOT modify

- `src/environments.py` — fixed environments
- `src/evaluate.py` — fixed evaluation harness
- `src/report.py` — report generator
- `scripts/run_experiment.py` — experiment runner
- `scripts/run_baselines.py` — baseline computation

## Metrics

<!-- CUSTOMIZE: list and describe your metrics -->
1. **prediction_accuracy** — PRIMARY. Higher is better.
2. **repr_growth_rate** — CONSTRAINT. Must be 0.0 (converged).
3. **total_representations** — INFORMATIONAL.

## Experiment Protocol

1. Read `output/experiment_summary.md` for past findings, then `src/model.py`
2. Hypothesize what change might improve the primary metric
3. Implement the change in `src/model.py`
4. Commit: `git add src/model.py && git commit -m "experiment: <description>"`
5. Run: `timeout 600 .venv/bin/python scripts/run_experiment.py --steps 100000 --tag "<description>"`
6. Evaluate results
7. KEEP if improved, REVERT otherwise
8. Validate kept changes with a longer run

## Research Directions

<!-- CUSTOMIZE: list promising directions for the agent -->
1. Direction A
2. Direction B

## Previously Failed Approaches

<!-- The agent will populate this via experiment_summary.md -->

## Tips

- Check `output/experiment_summary.md` for current metrics and past failures.
- Do NOT read `output/experiment_log.jsonl` — the summary has everything.
