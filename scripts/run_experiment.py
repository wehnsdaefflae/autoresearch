#!/usr/bin/env python3
"""Run one experiment — CUSTOMIZE for your research project.

This is the experiment runner called by run_autoresearch.sh.
Modify this file to set up your models, environments, and evaluation.

Usage:
    .venv/bin/python scripts/run_experiment.py --tag "desc" [--steps N] [--seed S]
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# CUSTOMIZE: import your model and environment
from src.model import Model
from src.environments import SimpleSequence
from src.evaluate import run_simulation, compute_metrics
from src.report import append_experiment

RESULTS_FILE = 'output/results.tsv'
RESULTS_HEADER = 'timestamp\ttag\tcommit\tprediction_accuracy\trepr_growth_rate\ttotal_representations\telapsed_s\tsteps\tseed\n'


def get_git_hash():
    try:
        r = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'],
                          capture_output=True, text=True, timeout=5)
        return r.stdout.strip() if r.returncode == 0 else 'nogit'
    except Exception:
        return 'nogit'


def ensure_results_file():
    os.makedirs('output', exist_ok=True)
    if not os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'w') as f:
            f.write(RESULTS_HEADER)


def main():
    parser = argparse.ArgumentParser(description='Run experiment')
    parser.add_argument('--steps', type=int, default=500_000)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--tag', type=str, default='experiment')
    args = parser.parse_args()

    print(f"=== Experiment: {args.tag} ===")
    print(f"Steps: {args.steps}, Seed: {args.seed}")

    # CUSTOMIZE: set up your models and environment
    env = SimpleSequence(seed=args.seed)
    models = {
        'model': Model(),
    }

    t0 = time.time()
    raw = run_simulation(models, env, total_steps=args.steps,
                         seed=args.seed, coupled=False, actions=('tick',))
    elapsed = time.time() - t0

    metrics = compute_metrics(raw['model'])

    print(f"\n--- Results ---")
    print(f"  accuracy: {metrics['prediction_accuracy']:.4f}")
    print(f"  reprs: {metrics['total_representations']}")
    print(f"  growth: {metrics['repr_growth_rate']:.6f}")
    print(f"  ({elapsed:.1f}s)")

    # Log to results.tsv
    ensure_results_file()
    with open(RESULTS_FILE, 'a') as f:
        f.write('\t'.join([
            datetime.now().isoformat(timespec='seconds'),
            args.tag, get_git_hash(),
            f"{metrics['prediction_accuracy']:.4f}",
            f"{metrics['repr_growth_rate']:.6f}",
            str(metrics['total_representations']),
            f"{elapsed:.1f}", str(args.steps), str(args.seed),
        ]) + '\n')

    # HTML report
    experiment_data = {
        'tag': args.tag,
        'steps': args.steps,
        'seed': args.seed,
        'elapsed_s': elapsed,
        'models': {
            'model': {
                'prediction_accuracy': metrics['prediction_accuracy'],
                'repr_growth_rate': metrics['repr_growth_rate'],
                'total_representations': metrics['total_representations'],
                'per_level': metrics['per_level'],
                'repr_history': metrics.get('repr_history', []),
                'accuracy_history': metrics.get('accuracy_history', []),
            },
        },
    }

    try:
        append_experiment(experiment_data)
        print("Report updated: output/report.html")
    except Exception as e:
        print(f"Warning: could not update report: {e}")

    # Auto-log to experiment_log.jsonl
    log_entry = {
        'timestamp': datetime.now().isoformat(timespec='seconds'),
        'tag': args.tag,
        'steps': args.steps,
        'seed': args.seed,
        'result': {
            'prediction_accuracy': metrics['prediction_accuracy'],
            'repr_growth_rate': metrics['repr_growth_rate'],
            'total_representations': metrics['total_representations'],
        },
    }
    try:
        with open('output/experiment_log.jsonl', 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    except Exception as e:
        print(f"Warning: could not write log: {e}")


if __name__ == '__main__':
    main()
