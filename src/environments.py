"""Example environment — REPLACE with your research environment.

Must implement:
    get_sensor_emission() -> tuple
    step(action) -> tuple  (returns new sensor)
"""


class SimpleSequence:
    """Repeating sequence environment for testing.

    Cycles through a fixed pattern. The model should learn to predict
    the next element given the current one and the action.
    """

    def __init__(self, pattern=('a', 'b', 'c', 'b'), seed=42):
        self.pattern = pattern
        self._idx = 0

    def get_sensor_emission(self):
        return (self.pattern[self._idx],)

    def step(self, action: str):
        self._idx = (self._idx + 1) % len(self.pattern)
        return self.get_sensor_emission()
