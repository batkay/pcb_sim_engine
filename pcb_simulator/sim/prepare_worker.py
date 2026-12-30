"""Build the mesh and job file outside the GUI process.

The mesh is pure Python plus shapely. Running it on a thread in the window
still holds the interpreter lock, so the window cannot repaint. This module
is started as its own process: python -m pcb_simulator.sim.prepare_worker REQUEST.json
"""

from __future__ import annotations

import json
import shutil
import sys
import traceback
from pathlib import Path

from ..board.codec import board_from_dict
from .job import prepare, prepare_pdn, write_job
from .job.codec import (
    crop_from_dict,
    mesh_settings_from_dict,
    mesh_to_dict,
    part_from_dict,
    port_from_dict,
    terminal_from_dict,
)


def _emit(payload: dict) -> None:
    print("PCB_PREP " + json.dumps(payload), flush=True)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("usage: python -m pcb_simulator.sim.prepare_worker REQUEST.json", file=sys.stderr)
        return 2
    request_path = Path(argv[0])
    try:
        request = json.loads(request_path.read_text(encoding="utf-8"))
        board = board_from_dict(request["board"])
        crop = crop_from_dict(request["crop"])
        mesh_settings = mesh_settings_from_dict(request["mesh_settings"])
        if request.get("kind") == "pdn":
            job, mesh, warnings = prepare_pdn(
                board,
                crop,
                request["power_net"],
                request["reference_net"],
                terminal_from_dict(request["vrm"]),
                [terminal_from_dict(item) for item in request.get("loads") or []],
                [part_from_dict(item) for item in request.get("parts") or []],
                mesh_settings,
                conductivity=float(request["conductivity"]),
                n_freq=int(request["n_freq"]),
                end_criteria=float(request["end_criteria"]),
                nr_ts=int(request["nr_ts"]),
                threads=request["threads"],
                progress=_emit,
            )
        else:
            job, mesh, warnings = prepare(
                board,
                crop,
                [port_from_dict(item) for item in request.get("ports") or []],
                mesh_settings,
                n_freq=int(request["n_freq"]),
                nr_ts=int(request["nr_ts"]),
                threads=request["threads"],
                progress=_emit,
                stop=str(request.get("stop") or "converged"),
                conductivity=float(request.get("conductivity") or 5.8e7),
            )
        job_dir = Path(request["job_dir"])
        if job_dir.exists():
            shutil.rmtree(job_dir, ignore_errors=True)
        job_dir.mkdir(parents=True, exist_ok=True)
        _emit({"event": "write"})
        write_job(job_dir, job)
        (job_dir / "prep_mesh.json").write_text(
            json.dumps({"mesh": mesh_to_dict(mesh), "warnings": list(warnings)}),
            encoding="utf-8",
        )
    except Exception as exc:
        traceback.print_exc()
        _emit({"event": "error", "message": str(exc)})
        return 3
    _emit(
        {
            "event": "ready",
            "count": mesh.cell_count,
            "cells": list(mesh.cells),
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
