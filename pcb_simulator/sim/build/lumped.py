"""PDN field run only: placed RLC parts and the VRM short.

The S-parameter job has neither key, so this adds nothing there.
"""

from __future__ import annotations


def add_lumped_parts(csx, job: dict, step) -> None:
    shorts = job.get("shorts") or []
    if shorts:
        pec = csx.AddMetal("vrm_short")
        for short in shorts:
            pec.AddBox(list(short["start"]), list(short["stop"]))
            step()
    for element in job.get("elements") or []:
        _add_series_rlc(csx, element)
        step()


def _add_series_rlc(csx, item: dict) -> None:
    """Series RLC. A pure inductor is a port instead, because that element often fails to decay."""
    values = {}
    if item.get("r_ohm"):
        values["R"] = float(item["r_ohm"])
    if item.get("l_h"):
        values["L"] = float(item["l_h"])
    if item.get("c_f"):
        values["C"] = float(item["c_f"])
    if not values:
        return
    kwargs = {"ny": str(item["ny"]), "caps": True, **values}
    try:
        from CSXCAD.CSProperties import LEtype

        kwargs["LEtype"] = LEtype.LE_SERIES
    except Exception:
        kwargs["LEtype"] = 1
    try:
        element = csx.AddLumpedElement(str(item["name"]), **kwargs)
    except TypeError:
        kwargs.pop("LEtype", None)
        element = csx.AddLumpedElement(str(item["name"]), **kwargs)
    element.AddBox(list(item["start"]), list(item["stop"]))
