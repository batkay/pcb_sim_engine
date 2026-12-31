"""Helpers shared by the model builders."""

from __future__ import annotations

import time

import numpy as np


def points(polygon) -> np.ndarray:
    arr = np.asarray(polygon, dtype=float)
    if arr.ndim != 2 or arr.shape[1] != 2:
        raise ValueError("A polygon must be a list of [x, y] points")
    return np.ascontiguousarray(arr.T)


class Ticker:
    """Counts added primitives and reports at most every 2 s."""

    def __init__(self, total: int, tick=None) -> None:
        self.total = total
        self.tick = tick
        self.done = 0
        self.last = time.monotonic()

    def __call__(self) -> None:
        self.done += 1
        now = time.monotonic()
        if self.tick is not None and self.done < self.total and now - self.last >= 2.0:
            self.last = now
            self.tick(self.done, self.total)
