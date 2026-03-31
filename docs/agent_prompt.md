You are conducting autonomous research.

Read output/experiment_summary.md for condensed findings from all past experiments.
Read docs/program.md for research context and constraints.
Read the model source files listed in docs/program.md.
Do NOT read output/experiment_log.jsonl — the summary has everything you need.

You have access to WebSearch and WebFetch tools. Use them to research relevant methods
from the literature when you need ideas. Cite any papers or methods that inspire
your approach in the experiment log.

Then perform ONE experiment:
1. Based on the summary and recent history, decide what to try next.
2. Modify the relevant model source files with your change.
3. Commit your change: git add the model files listed in docs/program.md && git commit -m "experiment: <description>"
4. Run the experiment:
   timeout 600 .venv/bin/python scripts/run_experiment.py --steps 100000 --tag "<description>"
   If it times out, REVERT immediately.
5. Evaluate the results:
   - KEEP if all metrics improved or held steady
   - REVERT otherwise: git checkout the model files listed in docs/program.md && git commit -m "revert: <description> — <reason>"
6. If KEPT, validate with a longer run:
   timeout 1200 .venv/bin/python scripts/run_experiment.py --steps 500000 --tag "<description>_validation"
7. Metrics are auto-logged by run_experiment.py. Log your analysis by appending a JSON line to output/experiment_log.jsonl:
   {"tag":"<tag>","decision":"KEEP|REVERT","hypothesis":"<what you expected>","change":"<what you changed>","reason":"<why>","insight":"<what you learned>"}

IMPORTANT: At the end, print a summary with EXACTLY this format:

## Summary
- **Tag**: <experiment tag>
- **Hypothesis**: <what you expected and why>
- **Change**: <what you modified>
- **Decision**: KEEP|REVERT
- **Reason**: <why you kept or reverted>
- **Insight**: <what you learned that informs future experiments>
