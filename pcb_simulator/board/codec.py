"""JSON form of a Board. Prepare and both clients share this, not pickle."""

from __future__ import annotations

from .board import Board, CopperPoly, Layer, Pad, StackLayer, Via


def board_to_dict(board: Board) -> dict:
    return {
        "name": board.name,
        "thickness_mm": board.thickness_mm,
        "layers": [_layer_to(item) for item in board.layers],
        "stackup": [_stack_to(item) for item in board.stackup],
        "nets": {str(key): value for key, value in board.nets.items()},
        "copper": [_copper_to(item) for item in board.copper],
        "vias": [_via_to(item) for item in board.vias],
        "pads": [_pad_to(item) for item in board.pads],
        "outline": _ring(board.outline) if board.outline else None,
        "holes": [_ring(hole) for hole in board.holes],
        "warnings": list(board.warnings),
        "assumed_stackup": bool(board.assumed_stackup),
    }


def board_from_dict(data: dict) -> Board:
    nets = {}
    for key, value in (data.get("nets") or {}).items():
        try:
            nets[int(key)] = str(value)
        except (TypeError, ValueError):
            continue
    outline = data.get("outline")
    return Board(
        name=str(data.get("name") or ""),
        thickness_mm=float(data.get("thickness_mm") or 0.0),
        layers=[_layer_from(item) for item in data.get("layers") or []],
        stackup=[_stack_from(item) for item in data.get("stackup") or []],
        nets=nets,
        copper=[_copper_from(item) for item in data.get("copper") or []],
        vias=[_via_from(item) for item in data.get("vias") or []],
        pads=[_pad_from(item) for item in data.get("pads") or []],
        outline=_ring_from(outline) if outline else None,
        holes=[_ring_from(hole) for hole in data.get("holes") or []],
        warnings=[str(item) for item in data.get("warnings") or []],
        assumed_stackup=bool(data.get("assumed_stackup")),
    )


def _xy(point) -> list[float]:
    return [float(point[0]), float(point[1])]


def _ring(points) -> list[list[float]]:
    return [_xy(point) for point in points]


def _ring_from(points) -> list[tuple[float, float]]:
    return [(float(point[0]), float(point[1])) for point in points]


def _layer_to(layer: Layer) -> dict:
    return {"id": layer.id, "name": layer.name, "kind": layer.kind, "user_name": layer.user_name}


def _layer_from(data: dict) -> Layer:
    return Layer(
        id=int(data.get("id") or 0),
        name=str(data.get("name") or ""),
        kind=str(data.get("kind") or ""),
        user_name=data.get("user_name"),
    )


def _stack_to(layer: StackLayer) -> dict:
    return {
        "name": layer.name,
        "kind": layer.kind,
        "thickness_mm": layer.thickness_mm,
        "material": layer.material,
        "eps_r": layer.eps_r,
        "loss_tangent": layer.loss_tangent,
        "z_mm": layer.z_mm,
    }


def _stack_from(data: dict) -> StackLayer:
    return StackLayer(
        name=str(data.get("name") or ""),
        kind=str(data.get("kind") or ""),
        thickness_mm=float(data.get("thickness_mm") or 0.0),
        material=data.get("material"),
        eps_r=_optional_float(data.get("eps_r")),
        loss_tangent=_optional_float(data.get("loss_tangent")),
        z_mm=_optional_float(data.get("z_mm")),
    )


def _copper_to(item: CopperPoly) -> dict:
    return {
        "points": _ring(item.points),
        "layer": item.layer,
        "net": item.net,
        "kind": item.kind,
        "holes": [_ring(hole) for hole in item.holes],
        "feature_mm": item.feature_mm,
        "source": item.source,
    }


def _copper_from(data: dict) -> CopperPoly:
    return CopperPoly(
        points=_ring_from(data.get("points") or []),
        layer=str(data.get("layer") or ""),
        net=str(data.get("net") or ""),
        kind=str(data.get("kind") or ""),
        holes=[_ring_from(hole) for hole in data.get("holes") or []],
        feature_mm=_optional_float(data.get("feature_mm")),
        source=str(data.get("source") or ""),
    )


def _via_to(via: Via) -> dict:
    return {
        "x": via.x,
        "y": via.y,
        "drill_mm": via.drill_mm,
        "size_mm": via.size_mm,
        "layers": list(via.layers),
        "net": via.net,
        "source": via.source,
    }


def _via_from(data: dict) -> Via:
    layers = list(data.get("layers") or ["", ""])
    while len(layers) < 2:
        layers.append("")
    return Via(
        x=float(data.get("x") or 0.0),
        y=float(data.get("y") or 0.0),
        drill_mm=float(data.get("drill_mm") or 0.0),
        size_mm=float(data.get("size_mm") or 0.0),
        layers=(str(layers[0]), str(layers[1])),
        net=str(data.get("net") or ""),
        source=str(data.get("source") or ""),
    )


def _pad_to(pad: Pad) -> dict:
    return {
        "footprint": pad.footprint,
        "name": pad.name,
        "net": pad.net,
        "layers": list(pad.layers),
        "center": _xy(pad.center),
        "points": _ring(pad.points),
        "drill_mm": pad.drill_mm,
        "source": pad.source,
    }


def _pad_from(data: dict) -> Pad:
    center = data.get("center") or [0.0, 0.0]
    return Pad(
        footprint=str(data.get("footprint") or ""),
        name=str(data.get("name") or ""),
        net=str(data.get("net") or ""),
        layers=[str(item) for item in data.get("layers") or []],
        center=(float(center[0]), float(center[1])),
        points=_ring_from(data.get("points") or []),
        drill_mm=_optional_float(data.get("drill_mm")),
        source=str(data.get("source") or ""),
    )


def _optional_float(value):
    if value is None or value == "":
        return None
    return float(value)
