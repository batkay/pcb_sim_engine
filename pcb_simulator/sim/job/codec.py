"""JSON form of a prepare request and of the mesh the preview draws."""

from __future__ import annotations

from dataclasses import asdict

from ...board.codec import board_from_dict, board_to_dict
from ...model.crop import CropSettings
from ...model.mesh import Mesh, MeshSettings, PortBox
from ...pdn.circuit import PdnPart, PdnTerminal


def crop_to_dict(crop: CropSettings) -> dict:
    data = asdict(crop)
    if data.get("rect") is not None:
        data["rect"] = list(data["rect"])
    return data


def crop_from_dict(data: dict) -> CropSettings:
    rect = data.get("rect")
    return CropSettings(
        mode=str(data.get("mode") or "crop"),
        rect=tuple(rect) if rect else None,
        margin_mm=float(data.get("margin_mm", 2.0)),
        selected_nets=list(data.get("selected_nets") or []),
        reference_net=str(data.get("reference_net") or "GND"),
        reference_nets=list(data.get("reference_nets") or []),
        signal_only=bool(data.get("signal_only")),
    )


def mesh_settings_to_dict(settings: MeshSettings) -> dict:
    return asdict(settings)


def mesh_settings_from_dict(data: dict) -> MeshSettings:
    known = MeshSettings()
    values = {}
    for name in known.__dataclass_fields__:
        if name in data:
            values[name] = data[name]
    return MeshSettings(**values)


def port_to_dict(port: PortBox) -> dict:
    return {
        "name": port.name,
        "r_ohm": port.r_ohm,
        "exc_dir": port.exc_dir,
        "start": list(port.start),
        "stop": list(port.stop),
        "net": port.net,
        "reference_net": port.reference_net,
        "footprint": port.footprint,
        "pad": port.pad,
        "marks": [list(port.marks[0]), list(port.marks[1])] if port.marks else None,
    }


def port_from_dict(data: dict) -> PortBox:
    marks = data.get("marks")
    parsed = None
    if marks and len(marks) == 2:
        parsed = (tuple(marks[0]), tuple(marks[1]))
    return PortBox(
        name=str(data["name"]),
        r_ohm=float(data["r_ohm"]),
        exc_dir=str(data["exc_dir"]),
        start=tuple(data["start"]),
        stop=tuple(data["stop"]),
        net=str(data.get("net") or ""),
        reference_net=str(data.get("reference_net") or ""),
        footprint=str(data.get("footprint") or ""),
        pad=str(data.get("pad") or ""),
        marks=parsed,
    )


def mesh_to_dict(mesh: Mesh) -> dict:
    return {
        "x": list(mesh.x),
        "y": list(mesh.y),
        "z": list(mesh.z),
        "dx_mm": mesh.dx_mm,
        "dx_max_mm": mesh.dx_max_mm,
        "warnings": list(mesh.warnings),
    }


def mesh_from_dict(data: dict) -> Mesh:
    return Mesh(
        x=[float(item) for item in data.get("x") or []],
        y=[float(item) for item in data.get("y") or []],
        z=[float(item) for item in data.get("z") or []],
        dx_mm=float(data.get("dx_mm") or 0.0),
        dx_max_mm=float(data.get("dx_max_mm") or 0.0),
        warnings=[str(item) for item in data.get("warnings") or []],
    )


def terminal_to_dict(item: PdnTerminal) -> dict:
    return asdict(item)


def terminal_from_dict(data: dict) -> PdnTerminal:
    return PdnTerminal(
        name=str(data.get("name") or ""),
        x=float(data.get("x") or 0.0),
        y=float(data.get("y") or 0.0),
        net=str(data.get("net") or ""),
        layer=str(data.get("layer") or ""),
        volts=float(data.get("volts", 1.0)),
        amps=float(data.get("amps", 0.1)),
        r_ohm=float(data.get("r_ohm") or 0.0),
        l_nh=float(data.get("l_nh") or 0.0),
        gx=_optional_float(data.get("gx")),
        gy=_optional_float(data.get("gy")),
        g_layer=str(data.get("g_layer") or ""),
    )


def part_to_dict(item: PdnPart) -> dict:
    return asdict(item)


def part_from_dict(data: dict) -> PdnPart:
    return PdnPart(
        name=str(data.get("name") or ""),
        ax=float(data.get("ax") or 0.0),
        ay=float(data.get("ay") or 0.0),
        net_a=str(data.get("net_a") or ""),
        bx=float(data.get("bx") or 0.0),
        by=float(data.get("by") or 0.0),
        net_b=str(data.get("net_b") or ""),
        r_ohm=_optional_float(data.get("r_ohm")),
        l_nh=_optional_float(data.get("l_nh")),
        c_nf=_optional_float(data.get("c_nf")),
        layer_a=str(data.get("layer_a") or ""),
        layer_b=str(data.get("layer_b") or ""),
    )


def request_to_dict(request: dict) -> dict:
    """Turn live Board / dataclass objects into JSON-safe values."""
    out = dict(request)
    board = out.get("board")
    if board is not None and not isinstance(board, dict):
        out["board"] = board_to_dict(board)
    crop = out.get("crop")
    if crop is not None and not isinstance(crop, dict):
        out["crop"] = crop_to_dict(crop)
    settings = out.get("mesh_settings")
    if settings is not None and not isinstance(settings, dict):
        out["mesh_settings"] = mesh_settings_to_dict(settings)
    ports = out.get("ports")
    if ports is not None:
        out["ports"] = [item if isinstance(item, dict) else port_to_dict(item) for item in ports]
    vrm = out.get("vrm")
    if vrm is not None and not isinstance(vrm, dict):
        out["vrm"] = terminal_to_dict(vrm)
    if "loads" in out:
        out["loads"] = [item if isinstance(item, dict) else terminal_to_dict(item) for item in out.get("loads") or []]
    if "parts" in out:
        out["parts"] = [item if isinstance(item, dict) else part_to_dict(item) for item in out.get("parts") or []]
    return out


def _optional_float(value):
    if value is None or value == "":
        return None
    return float(value)
