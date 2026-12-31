"""Mesh lines from the job. The job mesh is the mesh the preview drew."""

from __future__ import annotations

import numpy as np


def set_grid(csx, mesh: dict) -> None:
    grid = csx.GetGrid()
    grid.SetDeltaUnit(1e-3)
    for axis in ("x", "y", "z"):
        grid.SetLines(axis, np.asarray(mesh[axis], dtype=float))


def cell_counts(mesh: dict) -> tuple[int, int, int]:
    return (len(mesh["x"]) - 1, len(mesh["y"]) - 1, len(mesh["z"]) - 1)


def min_cell_mm(mesh: dict) -> float:
    spans = []
    for axis in ("x", "y", "z"):
        lines = mesh.get(axis) or []
        if len(lines) < 2:
            continue
        spans.append(min(abs(float(b) - float(a)) for a, b in zip(lines, lines[1:])))
    return min(spans) if spans else 0.0
