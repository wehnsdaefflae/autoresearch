"""Example model — REPLACE with your research model.

This is the file the autoresearch agent modifies. It must implement
the model interface expected by src/evaluate.py:
    predict(action) -> prediction | None
    update(action, sensor) -> None
    get_repr_counts() -> dict[int, int]
    record_state() -> None
    repr_counts_history: list[dict[int, int]]
"""


class Model:
    """Placeholder model that always predicts the last observation."""

    def __init__(self):
        self._last_sensor = None
        self.total_steps = 0
        self.repr_counts_history: list[dict[int, int]] = []

    def predict(self, motor: str):
        return self._last_sensor

    def update(self, motor: str, sensor) -> None:
        self._last_sensor = sensor
        self.total_steps += 1

    def get_repr_counts(self) -> dict[int, int]:
        return {0: 1}

    def record_state(self) -> None:
        self.repr_counts_history.append(self.get_repr_counts())
