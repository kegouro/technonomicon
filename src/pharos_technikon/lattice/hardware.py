from __future__ import annotations

import os
import platform
import sys

from ..models import FrozenModel


class HardwareProfile(FrozenModel):
    platform: str
    architecture: str
    cpu_count: int
    total_ram_kib: int | None = None
    available_ram_kib: int | None = None
    python_version: str
    optional_gpu_description: str | None = None
    measurement_limitations: tuple[str, ...] = ()


def detect_hardware_profile() -> HardwareProfile:
    plat = sys.platform
    arch = platform.machine()
    cpus = os.cpu_count() or 1
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

    total_ram: int | None = None
    available_ram: int | None = None
    limitations: list[str] = []

    # Try reading Linux /proc/meminfo
    try:
        meminfo_path = "/proc/meminfo"
        if os.path.exists(meminfo_path):
            with open(meminfo_path, encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        total_ram = int(line.split()[1])
                    elif line.startswith("MemAvailable:"):
                        available_ram = int(line.split()[1])
    except Exception as exc:
        limitations.append(f"Could not read /proc/meminfo: {exc}")

    if total_ram is None:
        limitations.append("RAM capacity not directly measurable via /proc/meminfo")

    limitations.append("GPU detection disabled by default (no external tools invoked)")

    return HardwareProfile(
        platform=plat,
        architecture=arch,
        cpu_count=cpus,
        total_ram_kib=total_ram,
        available_ram_kib=available_ram,
        python_version=py_ver,
        optional_gpu_description=None,
        measurement_limitations=tuple(limitations),
    )
