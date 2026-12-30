# Agent notes

Engine for the PCB simulator: import a board, crop it, attach lumped ports, run openEMS, compute S, Z, and TDR. `README.md` is the user-facing description of the assumptions. This file is how to change the code. When this file and the code disagree, trust the code, then update this file.

The desktop UI and the KiCad plugin live in other repos and pin this one as a submodule. Do not import PySide6, matplotlib, or a client package from here.

## Working agreement

- Keep solver assumptions in `README.md`. Update that section when one changes. Do not add other docs unless the user asks.
- User boards live outside this repo. Do not copy one in, do not commit one, and do not recursively list a large board directory.
- Do not start an openEMS solve unless the user asks. The fast tests are the usual checks.
- No circular imports. `tests/test_import_cycles.py` fails on any loop in `pcb_simulator/`.
- Keep files small. Aim for under about 400 lines. Files already over that, to split rather than grow: `importers/odb.py`, `model/mesh.py`, `importers/kicad.py`, `pdn/circuit.py`, `importers/ipc2581.py`.
- The shell here is PowerShell 5.1. Chain commands with `;`. A double-quoted `py -3 -c` string treats `[...]` as a wildcard; write a temporary `.py` and delete it.

## Check your work

```
py -3 -m pytest tests -q --tb=line -m "not slow"
```

`tests/test_microstrip_openems.py` is the slow test. Leave it alone unless the user asks to re-run or change it.

## Where the code lives

| Path | What it owns |
| --- | --- |
| `pcb_simulator/importers/` | KiCad, ODB++, IPC-2581. `load.py` chooses the file |
| `pcb_simulator/board/` | Polygons and stackup. `codec.py` is the JSON form of a Board |
| `pcb_simulator/model/` | Crop, mesh, ports, trace path |
| `pcb_simulator/sim/` | prepare_worker, job, openEMS build, stop, worker |
| `pcb_simulator/calc/` | S, Z, TDR, Touchstone, CSV |
| `pcb_simulator/pdn/` | DC IR drop and AC plane impedance |
| `pcb_simulator/project.py` | `.pcbsim.json` |
| `pcb_simulator/extrapolate/` | Tail fit |

Prepare reads `REQUEST.json` and writes `job.json` plus `prep_mesh.json`. The worker reads `job.json`.
