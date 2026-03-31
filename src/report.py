"""HTML report generator with interactive Plotly charts.

Generates a multi-page report:
- output/report.html: latest experiment + index linking to all past experiments
- output/reports/<N>_<tag>.html: individual experiment pages

CUSTOMIZE: Add domain-specific plots by defining functions and calling them
from _render_experiment_section(). See the CUSTOMIZE markers below.
"""

import json
import os
import re
from datetime import datetime
from html import escape

import plotly.graph_objects as go

# Import project config for metric definitions
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from project_config import METRICS, REPORT_COLUMNS


# ---------------------------------------------------------------------------
# Generic plot helpers
# ---------------------------------------------------------------------------

def _plot_accuracy_over_time(experiment: dict) -> str | None:
    """Line chart showing cumulative accuracy over time for all models."""
    models = experiment.get('models', {})

    # CUSTOMIZE: adjust model names and colors for your project
    colors = {'model': '#2a6496', 'baseline_1': '#d44', 'baseline_2': '#e07b39',
              'oracle': '#5a5', 'random': '#bbb'}

    fig = go.Figure()
    has_data = False

    for name, mdata in models.items():
        acc_history = mdata.get('accuracy_history', [])
        if not acc_history:
            continue
        has_data = True
        steps = experiment.get('steps', len(acc_history) * 1000)
        x = [i * steps / len(acc_history) for i in range(len(acc_history))]
        width = 2.5 if name == next(iter(models)) else 1.5
        fig.add_trace(go.Scatter(
            x=x, y=acc_history, mode='lines', name=name,
            line=dict(color=colors.get(name, '#333'), width=width),
        ))

    if not has_data:
        return None

    fig.update_layout(
        title='Prediction Accuracy Over Time (cumulative)',
        xaxis_title='Step', yaxis_title='Accuracy', yaxis_range=[0, 1],
        height=400, margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def _plot_repr_growth(experiment: dict) -> str:
    """Stacked step area: representation count per level over time."""
    # Uses the first model's repr_history
    first_model = next(iter(experiment.get('models', {}).values()), {})
    history = first_model.get('repr_history', [])

    if not history:
        return '<p>No representation history</p>'

    all_levels = sorted({lv for snap in history for lv in snap})
    steps = experiment.get('steps', len(history) * 1000)
    x = [i * steps / len(history) for i in range(len(history))]

    blues = ['#c6dbef', '#6baed6', '#2171b5', '#08306b', '#041636', '#020b18']

    fig = go.Figure()
    for i, lv in enumerate(all_levels):
        y = [snap.get(lv, 0) for snap in history]
        color = blues[min(i, len(blues) - 1)]
        fig.add_trace(go.Scatter(
            x=x, y=y, name=f'Level {lv}',
            mode='lines', line=dict(width=0, shape='hv', color=color),
            stackgroup='reprs', fillcolor=color,
        ))

    fig.update_layout(
        title='Representations Per Level Over Time',
        xaxis_title='Step', yaxis_title='Representations',
        height=400, margin=dict(l=60, r=40, t=50, b=40),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------

_CSS = """
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0; padding: 0;
    background: #f5f5f5; color: #333;
}
header {
    background: #1a1a2e; color: #eee; padding: 24px 32px;
}
header h1 { margin: 0 0 4px 0; font-size: 1.6em; }
header .timestamp { font-size: 0.85em; color: #aaa; }
main { max-width: 1100px; margin: 24px auto; padding: 0 16px; }
.summary-table, .metrics-table {
    width: 100%; border-collapse: collapse; margin: 16px 0;
    font-size: 0.9em;
}
.summary-table th, .metrics-table th {
    background: #2a2a40; color: #eee;
    padding: 8px 12px; text-align: left;
}
.summary-table td, .metrics-table td {
    padding: 8px 12px; border-bottom: 1px solid #ddd;
}
.summary-table tr:nth-child(even) td,
.metrics-table tr:nth-child(even) td { background: #f0f0f0; }
.summary-table tr:nth-child(odd) td,
.metrics-table tr:nth-child(odd) td { background: #fff; }
.experiment-section {
    background: #fff; border-radius: 6px; padding: 20px 24px;
    margin: 24px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
.experiment-section h2 {
    margin-top: 0; border-bottom: 2px solid #2a6496; padding-bottom: 6px;
}
.experiment-section h3 { color: #2a6496; margin-top: 24px; }
.plot { margin: 16px 0; }
a.back-link { display: inline-block; margin-bottom: 16px; color: #2a6496; }
"""


# ---------------------------------------------------------------------------
# Experiment rendering
# ---------------------------------------------------------------------------

def _render_experiment_section(experiment: dict) -> str:
    """Render a full experiment section. CUSTOMIZE: add domain-specific plots."""
    tag = escape(experiment.get('tag', 'Experiment'))
    steps = experiment.get('steps', '')
    seed = experiment.get('seed', '')

    parts = []

    # Accuracy over time
    acc_chart = _plot_accuracy_over_time(experiment)
    if acc_chart:
        parts.append(f'<div class="plot">{acc_chart}</div>')

    # Representation growth
    parts.append(f'<div class="plot">{_plot_repr_growth(experiment)}</div>')

    # CUSTOMIZE: Add your domain-specific plots here, e.g.:
    # env_chart = _plot_my_environment(experiment)
    # if env_chart:
    #     parts.append(f'<div class="plot">{env_chart}</div>')

    # Metrics table
    first_model = next(iter(experiment.get('models', {}).values()), {})
    rows = []
    for key, name, fmt in METRICS:
        val = first_model.get(key, '')
        if val != '':
            try:
                rows.append(f'<tr><td>{name}</td><td>{val:{fmt}}</td></tr>')
            except (ValueError, TypeError):
                rows.append(f'<tr><td>{name}</td><td>{val}</td></tr>')

    metrics_html = ''
    if rows:
        metrics_html = (
            '<table class="metrics-table">'
            '<tr><th>Metric</th><th>Value</th></tr>'
            + '\n'.join(rows) + '</table>'
        )

    return (
        f'<div class="experiment-section">'
        f'<h2>{tag}</h2>'
        f'<p><strong>Steps:</strong> {steps} &nbsp; '
        f'<strong>Seed:</strong> {seed}</p>'
        + '\n'.join(parts)
        + metrics_html
        + '</div>'
    )


# ---------------------------------------------------------------------------
# Index table
# ---------------------------------------------------------------------------

def _render_index_table(index: list[dict]) -> str:
    rows = []
    for entry in reversed(index):
        tag = escape(entry.get('tag', ''))
        timestamp = escape(entry.get('timestamp', ''))
        steps = entry.get('steps', '')
        filename = entry.get('filename', '')

        cols = [f'<td><a href="reports/{escape(filename)}">{tag}</a></td>',
                f'<td>{timestamp}</td>', f'<td>{steps}</td>']

        for key, header, fmt_fn in REPORT_COLUMNS:
            val = entry.get(key, '')
            cols.append(f'<td>{fmt_fn(val)}</td>')

        rows.append('<tr>' + ''.join(cols) + '</tr>')

    headers = ('<th>Experiment</th><th>Date/Time</th><th>Steps</th>'
               + ''.join(f'<th>{h}</th>' for _, h, _ in REPORT_COLUMNS))

    return (
        f'<table class="summary-table"><tr>{headers}</tr>'
        + '\n'.join(rows) + '</table>'
    )


# ---------------------------------------------------------------------------
# Index helpers
# ---------------------------------------------------------------------------

def _make_index_entry(exp: dict, filename: str) -> dict:
    entry = {
        'tag': exp.get('tag', ''),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'steps': exp.get('steps', ''),
        'filename': filename,
    }
    first_model = next(iter(exp.get('models', {}).values()), {})
    for key, _, _ in REPORT_COLUMNS:
        entry[key] = first_model.get(key, '')
    return entry


_INDEX_FILE = 'output/report_index.json'
_REPORTS_DIR = 'output/reports'


def _load_index():
    if os.path.exists(_INDEX_FILE):
        with open(_INDEX_FILE) as f:
            return json.load(f)
    return []


def _save_index(index):
    with open(_INDEX_FILE, 'w') as f:
        json.dump(index, f, indent=2)


def _make_page(body, title, back_link=None):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    back = (f'<a class="back-link" href="{back_link}">&larr; Back to overview</a>'
            if back_link else '')
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{escape(title)}</title>\n'
        '<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>\n'
        f'<style>{_CSS}</style>\n'
        '</head>\n<body>\n'
        '<header>\n'
        f'<h1>{escape(title)}</h1>\n'
        f'<div class="timestamp">Generated: {timestamp}</div>\n'
        '</header>\n'
        f'<main>\n{back}\n{body}\n</main>\n</body>\n</html>\n'
    )


def _sanitize_filename(tag):
    safe = re.sub(r'[^\w\-]', '_', tag).strip('_')
    return safe[:80] or 'experiment'


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_report(experiments, output_path='output/report.html'):
    os.makedirs(_REPORTS_DIR, exist_ok=True)
    index = []
    for i, exp in enumerate(experiments):
        filename = f'{i:04d}_{_sanitize_filename(exp.get("tag", ""))}.html'
        section = _render_experiment_section(exp)
        page = _make_page(section, exp.get('tag', f'Experiment {i}'),
                          back_link='../report.html')
        with open(os.path.join(_REPORTS_DIR, filename), 'w') as f:
            f.write(page)
        index.append(_make_index_entry(exp, filename))
    _save_index(index)
    latest = _render_experiment_section(experiments[-1]) if experiments else ''
    body = f'<h2>Latest Experiment</h2>\n{latest}\n<h2>All Experiments</h2>\n{_render_index_table(index)}'
    with open(output_path, 'w') as f:
        f.write(_make_page(body, 'Autoresearch Report'))


def append_experiment(experiment, output_path='output/report.html'):
    os.makedirs(_REPORTS_DIR, exist_ok=True)
    index = _load_index()
    i = len(index)
    filename = f'{i:04d}_{_sanitize_filename(experiment.get("tag", ""))}.html'
    section = _render_experiment_section(experiment)
    page = _make_page(section, experiment.get('tag', f'Experiment {i}'),
                      back_link='../report.html')
    with open(os.path.join(_REPORTS_DIR, filename), 'w') as f:
        f.write(page)
    index.append(_make_index_entry(experiment, filename))
    _save_index(index)
    body = f'<h2>Latest Experiment</h2>\n{section}\n<h2>All Experiments</h2>\n{_render_index_table(index)}'
    with open(output_path, 'w') as f:
        f.write(_make_page(body, 'Autoresearch Report'))
