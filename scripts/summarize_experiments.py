#!/usr/bin/env python3
"""Summarize output/experiment_log.jsonl into output/experiment_summary.md.

Run automatically by run_autoresearch.sh before each experiment.
Merges auto-logged metrics with decisions from git history.
"""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from project_config import PRIMARY_METRIC, METRICS

LOG_FILE = 'output/experiment_log.jsonl'
SUMMARY_FILE = 'output/experiment_summary.md'


def load_entries():
    if not os.path.exists(LOG_FILE):
        return []
    entries = []
    with open(LOG_FILE) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return entries


def get_git_decisions():
    """Extract keep/revert decisions from git commit messages."""
    decisions = {}
    try:
        result = subprocess.run(
            ['git', 'log', '--oneline', '--all', '-200'],
            capture_output=True, text=True, timeout=5
        )
        for line in result.stdout.strip().split('\n'):
            if not line:
                continue
            parts = line.split(' ', 1)
            if len(parts) < 2:
                continue
            msg = parts[1]
            if msg.startswith('revert: '):
                tag = msg[8:].split(' — ')[0].split(' - ')[0].strip()
                decisions[tag] = 'REVERT'
            elif msg.startswith('experiment: '):
                tag = msg[12:].strip()
                if tag not in decisions:
                    decisions[tag] = 'KEEP'
    except Exception:
        pass
    return decisions


def merge_entries(entries):
    by_tag = {}
    for e in entries:
        tag = e.get('tag', '')
        if not tag:
            continue
        if tag not in by_tag:
            by_tag[tag] = {}
        by_tag[tag].update(e)
    return list(by_tag.values())


def _get_metric(e, key):
    """Get a metric from either result dict or top-level."""
    r = e.get('result', {})
    return r.get(key, e.get(key, 0))


def summarize(experiments, git_decisions):
    for e in experiments:
        tag = e.get('tag', '')
        if 'decision' not in e and tag in git_decisions:
            e['decision'] = git_decisions[tag]

    kept = [e for e in experiments if e.get('decision') == 'KEEP']
    reverted = [e for e in experiments if e.get('decision') == 'REVERT']
    other = [e for e in experiments if e.get('decision') not in ('KEEP', 'REVERT')]

    # Best by primary metric
    best = max((e for e in kept + other if _get_metric(e, PRIMARY_METRIC)),
               key=lambda e: _get_metric(e, PRIMARY_METRIC), default=None)

    # Group reverted by failure pattern
    failed_patterns = {}
    for e in reverted:
        insight = e.get('insight', '')
        tag = e.get('tag', '')
        reason = insight.split('.')[0] if insight else tag
        grouped = False
        for pattern in failed_patterns:
            if pattern.lower() in reason.lower() or reason.lower() in pattern.lower():
                failed_patterns[pattern].append(tag)
                grouped = True
                break
        if not grouped:
            failed_patterns[reason] = [tag]

    lines = ['# Experiment Summary (auto-generated)', '']
    lines.append(f'Total experiments: {len(experiments)} '
                 f'({len(kept)} kept, {len(reverted)} reverted, {len(other)} other)')
    lines.append('')

    if best:
        lines.append('## Current Best')
        lines.append(f'- **Tag**: {best.get("tag", "?")}')
        for key, name, fmt in METRICS:
            val = _get_metric(best, key)
            lines.append(f'- **{name}**: {val}')
        lines.append('')

    if kept:
        lines.append('## What Worked (KEPT)')
        for e in kept:
            val = _get_metric(e, PRIMARY_METRIC)
            lines.append(f'- **{e.get("tag", "?")}** ({PRIMARY_METRIC}={val})')
            if e.get('change'):
                lines.append(f'  - Change: {e["change"]}')
            if e.get('insight'):
                lines.append(f'  - Insight: {e["insight"]}')
        lines.append('')

    if reverted:
        lines.append('## Key Failure Patterns — DO NOT RETRY')
        for pattern, tags in sorted(failed_patterns.items(), key=lambda x: -len(x[1]))[:15]:
            tag_list = ', '.join(tags[:3])
            if len(tags) > 3:
                tag_list += f', ... ({len(tags)} total)'
            lines.append(f'- **{pattern}** [{tag_list}]')
        lines.append('')

    lines.append('## Recent Experiments (last 5)')
    for e in experiments[-5:]:
        val = _get_metric(e, PRIMARY_METRIC)
        decision = e.get('decision', '?')
        lines.append(f'- {e.get("tag", "?")}: {PRIMARY_METRIC}={val}, decision={decision}')
    lines.append('')

    lines.append('## Research Directions')
    lines.append('See docs/program.md for current research directions.')
    lines.append('')

    return '\n'.join(lines)


def main():
    entries = load_entries()
    if not entries:
        with open(SUMMARY_FILE, 'w') as f:
            f.write('# Experiment Summary\n\nNo experiments yet. '
                    'Read docs/program.md for research directions.\n')
        return

    git_decisions = get_git_decisions()
    experiments = merge_entries(entries)
    summary = summarize(experiments, git_decisions)
    with open(SUMMARY_FILE, 'w') as f:
        f.write(summary)
    print(f"Summarized {len(experiments)} experiments → {SUMMARY_FILE}")


if __name__ == '__main__':
    main()
