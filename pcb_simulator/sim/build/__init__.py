"""Turn ``job.json`` into the openEMS model for one excitation.

One file per part of the model: ``grid.py`` the mesh lines, ``copper.py``
the foil and vias, ``lumped.py`` the PDN parts and VRM short,
``boundary.py`` MUR or PML, ``ports.py`` the lumped ports. Dielectric
layers come from ``sim/dielectric``.
"""

from __future__ import annotations

from ..dielectric.material import add_dielectric
from ..source import source_hz
from ._shapes import Ticker, points
from .boundary import set_boundary
from .copper import add_copper
from .grid import set_grid
from .lumped import add_lumped_parts
from .ports import add_ports


def build(job: dict, excite_index: int, tick=None):
    """``(fdtd, ports)`` for driving port ``excite_index``. Other ports are terminated."""
    from CSXCAD import ContinuousStructure
    import openEMS

    csx = ContinuousStructure()
    set_grid(csx, job["mesh"])
    dielectric = sum(len(mat["polygons"]) for mat in job["materials"])
    extras = len(job.get("elements") or []) + len(job.get("shorts") or [])
    step = Ticker(len(job["metals"]) + len(job["vias"]) + dielectric + extras, tick)
    add_copper(csx, job, step)
    add_lumped_parts(csx, job, step)
    for mat in job["materials"]:
        prop = add_dielectric(csx, mat)
        height = float(mat["z1"]) - float(mat["z0"])
        for tri in mat["polygons"]:
            prop.AddLinPoly(points(tri), "z", float(mat["z0"]), height, priority=0)
            step()
    fdtd = openEMS.openEMS(NrTS=int(job["nr_ts"]), EndCriteria=float(job["end_criteria"]))
    fdtd.SetCSX(csx)
    set_boundary(fdtd, job)
    fdtd.SetGaussExcite(0, source_hz(job))
    return fdtd, add_ports(fdtd, job, excite_index)
