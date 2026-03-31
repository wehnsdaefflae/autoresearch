"""Generic simulation loop and metrics computation.

Models must implement:
    predict(action) -> prediction | None
    update(action, sensor) -> None
    get_repr_counts() -> dict[int, int]
    record_state() -> None
    repr_counts_history: list[dict[int, int]]

Environments must implement:
    get_sensor_emission() -> tuple
    step(action) -> tuple  (returns new sensor)
"""

import random
import sys
import time

RECORD_INTERVAL = 1000
PROGRESS_INTERVAL = 10000
CONVERGENCE_WINDOW = 0.2
SLOWDOWN_THRESHOLD = 0.1


def run_simulation(models: dict, env, total_steps: int = 500_000,
                   seed: int = 42, coupled: bool = True,
                   actions: tuple = ('tick',)) -> dict:
    """Run all models on the same environment trajectory.

    Returns dict keyed by model name with simulation data.
    """
    rng = random.Random(seed)
    uncoupled_action = 'tick'

    tracking = {name: {'prediction_hits': 0, 'prediction_total': 0,
                       'accuracy_history': []}
                for name in models}

    sensor = env.get_sensor_emission()
    _start_time = time.time()
    _initial_rate = None

    for t in range(total_steps):
        action = rng.choice(actions) if coupled else uncoupled_action
        next_sensor = env.step(action)

        if t > 0:
            for name, model in models.items():
                predicted = model.predict(action)
                tracking[name]['prediction_total'] += 1
                if predicted is not None and predicted == next_sensor:
                    tracking[name]['prediction_hits'] += 1

        for name, model in models.items():
            model.update(action, next_sensor)

        # Track position per active representation (if supported)
        if hasattr(env, 'agent_pos'):
            for name, model in models.items():
                if hasattr(model, 'record_position'):
                    model.record_position(env.agent_pos)

        sensor = next_sensor

        if (t + 1) % RECORD_INTERVAL == 0:
            for name, model in models.items():
                model.record_state()
                tr = tracking[name]
                acc = (tr['prediction_hits'] / tr['prediction_total']
                       if tr['prediction_total'] > 0 else 0.0)
                tr['accuracy_history'].append(acc)

        if (t + 1) % PROGRESS_INTERVAL == 0:
            pct = (t + 1) / total_steps * 100
            elapsed = time.time() - _start_time
            rate = (t + 1) / elapsed if elapsed > 0 else 0

            # Show first model's repr count in progress
            first_model = next(iter(models.values()))
            counts = first_model.get_repr_counts()
            repr_info = f"  reprs={sum(counts.values()):>5d}"

            if _initial_rate is None and rate > 0:
                _initial_rate = rate
            slowdown = ''
            if (_initial_rate is not None and rate > 0
                    and rate < _initial_rate * SLOWDOWN_THRESHOLD):
                slowdown = f'  !! SLOW ({rate/_initial_rate:.0%} of initial)'

            sys.stderr.write(
                f"\r  [{pct:5.1f}%] step {t+1:>8d}/{total_steps}"
                f"{repr_info}  {rate:,.0f} steps/s{slowdown}   "
            )
            sys.stderr.flush()

    if total_steps >= PROGRESS_INTERVAL:
        sys.stderr.write("\n")

    for model in models.values():
        model.record_state()

    results = {}
    for name, model in models.items():
        results[name] = {
            'prediction_hits': tracking[name]['prediction_hits'],
            'prediction_total': tracking[name]['prediction_total'],
            'accuracy_history': tracking[name]['accuracy_history'],
            'repr_history': model.repr_counts_history,
            'final_repr_counts': model.get_repr_counts(),
            'total_steps': total_steps,
        }

    return results


def compute_metrics(sim_result: dict) -> dict:
    """Compute key metrics from a single model's simulation results."""
    history = sim_result['repr_history']
    total_steps = sim_result['total_steps']
    final_counts = sim_result['final_repr_counts']

    def total_reprs(counts_dict):
        return sum(counts_dict.values())

    total_at_end = total_reprs(final_counts)

    n_records = len(history)
    idx_80 = max(0, int(n_records * (1.0 - CONVERGENCE_WINDOW)) - 1)
    total_at_80 = total_reprs(history[idx_80]) if history else 0

    steps_in_window = total_steps * CONVERGENCE_WINDOW
    repr_growth_rate = ((total_at_end - total_at_80) / steps_in_window
                        if steps_in_window > 0 else 0.0)

    hits = sim_result['prediction_hits']
    total_pred = sim_result['prediction_total']
    prediction_accuracy = hits / total_pred if total_pred > 0 else 0.0

    return {
        'repr_growth_rate': repr_growth_rate,
        'prediction_accuracy': prediction_accuracy,
        'total_representations': total_at_end,
        'per_level': dict(sorted(final_counts.items())),
        'repr_history': history,
        'accuracy_history': sim_result.get('accuracy_history', []),
    }
