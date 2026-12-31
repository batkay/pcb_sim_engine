"""Boundary on the Run tab: ``mur`` or ``pml``. Anything else is PML."""

from __future__ import annotations


def set_boundary(fdtd, job: dict) -> None:
    if str(job.get("boundary") or "pml") == "mur":
        fdtd.SetBoundaryCond(["MUR"] * 6)
        return
    pml = int(job.get("pml") or 8)
    fdtd.SetBoundaryCond([f"PML_{pml}"] * 6)
