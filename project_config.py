"""Project configuration for the autoresearch pipeline.

Customize this file for your specific research project. The summarizer
and report generator read from here to know which metrics matter.
"""

# Primary metric used to rank experiments (higher = better)
PRIMARY_METRIC = 'prediction_accuracy'

# All metrics to track and display in summaries
# Each entry: (key_in_result_dict, display_name, format_string)
METRICS = [
    ('prediction_accuracy', 'Accuracy', '.4f'),
    ('repr_growth_rate', 'Growth Rate', '.6f'),
    ('total_representations', 'Representations', 'd'),
]

# Columns for the report index table
# Each entry: (key_in_index_entry, column_header, format_function)
REPORT_COLUMNS = [
    ('prediction_accuracy', 'Accuracy', lambda v: f'{v:.4f}' if isinstance(v, float) and v else ''),
]

# Model files that the autoresearch agent can modify
MODEL_FILES = ['src/model.py']
