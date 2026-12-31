"""Lumped ports. Only the driven port is excited; the rest are terminations."""

from __future__ import annotations


def add_ports(fdtd, job: dict, excite_index: int) -> list:
    ports = []
    for index, port in enumerate(job["ports"]):
        ports.append(
            fdtd.AddLumpedPort(
                index + 1,
                float(port["R"]),
                port["start"],
                port["stop"],
                port["exc_dir"],
                excite=1 if index == excite_index else 0,
            )
        )
    return ports
