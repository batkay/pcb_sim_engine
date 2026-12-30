"""The engine package does not import Qt or a client UI."""

import subprocess
import sys
from pathlib import Path


def test_engine_import_does_not_load_qt_or_a_client():
    root = Path(__file__).resolve().parents[1]
    script = (
        "import pcb_simulator, pcb_simulator.sim.worker, pcb_simulator.sim.prepare_worker, "
        "pcb_simulator.importers, pcb_simulator.pdn, sys; "
        "assert not any(name.startswith('PySide6') or name.startswith('pcb_simulator_ui') "
        "or name.startswith('matplotlib') for name in sys.modules)"
    )
    subprocess.check_call([sys.executable, "-c", script], cwd=root)
