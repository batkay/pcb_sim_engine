"""Copper as lossy foil, and vias as solid copper cylinders.

Every trace, pad, and pour is an openEMS conducting sheet with the stackup
foil thickness. Thickness is passed in metres, as in the openEMS 35 µm example.
Both planes of a stack usually share a thickness, so they are two polygons on
one sheet. Vias are cylinders of the drill radius with the job conductivity.
"""

from __future__ import annotations

from ._shapes import points

_DEFAULT_SIGMA = 5.8e7
_DEFAULT_THICKNESS_M = 35e-6


def add_copper(csx, job: dict, step) -> None:
    conductivity = float(job.get("conductivity") or _DEFAULT_SIGMA)
    foils: dict[float, object] = {}
    for item in job["metals"]:
        thickness = float(item.get("thickness_m") or _DEFAULT_THICKNESS_M)
        foil = foils.get(thickness)
        if foil is None:
            foil = csx.AddConductingSheet(
                f"foil_{len(foils)}", conductivity=conductivity, thickness=thickness
            )
            foils[thickness] = foil
        foil.AddPolygon(points(item["polygon"]), "z", float(item["z"]), priority=int(item["priority"]))
        step()
    if not job["vias"]:
        return
    barrel = csx.AddMaterial("via_copper")
    barrel.SetMaterialProperty(epsilon=1.0, kappa=conductivity)
    for via in job["vias"]:
        barrel.AddCylinder(
            [via["x"], via["y"], via["z0"]],
            [via["x"], via["y"], via["z1"]],
            float(via["r"]),
            priority=int(via["priority"]),
        )
        step()
