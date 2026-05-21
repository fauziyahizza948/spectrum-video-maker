"""Light-weight hardware monitor used by the dashboard and resource panels.

Avoids hard dependencies on platform-specific tooling: GPU/VRAM stats are
collected via NVIDIA's ``nvidia-smi`` CLI when present and silently skipped
otherwise. CPU/RAM use :mod:`psutil`.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass

try:
    import psutil  # type: ignore
except Exception:  # pragma: no cover
    psutil = None  # type: ignore


@dataclass
class HardwareSnapshot:
    cpu_percent: float
    ram_percent: float
    ram_used_gb: float
    ram_total_gb: float
    gpu_name: str | None
    gpu_percent: float | None
    vram_used_mb: float | None
    vram_total_mb: float | None
    gpu_temp_c: float | None

    def warning_level(self) -> str:
        """Return ``"ok"``, ``"warn"`` or ``"danger"`` for the worst metric."""

        worst = "ok"
        for value in (self.cpu_percent, self.ram_percent, self.gpu_percent or 0.0):
            if value >= 95.0:
                return "danger"
            if value >= 80.0:
                worst = "warn"
        if self.gpu_temp_c is not None and self.gpu_temp_c >= 88.0:
            return "danger"
        return worst


def _query_nvidia() -> tuple[str, float, float, float, float] | None:
    """Return (name, gpu_util, vram_used_mb, vram_total_mb, temp_c) via nvidia-smi."""

    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=2,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0 or not out.stdout.strip():
        return None
    line = out.stdout.strip().splitlines()[0]
    parts = [p.strip() for p in line.split(",")]
    if len(parts) < 5:
        return None
    try:
        name = parts[0]
        util = float(parts[1])
        used = float(parts[2])
        total = float(parts[3])
        temp = float(parts[4])
    except ValueError:
        return None
    return name, util, used, total, temp


def snapshot() -> HardwareSnapshot:
    """Capture a current hardware snapshot. Safe to call frequently (~1Hz)."""

    if psutil is not None:
        vm = psutil.virtual_memory()
        cpu = float(psutil.cpu_percent(interval=None))
        ram_total = vm.total / (1024**3)
        ram_used = (vm.total - vm.available) / (1024**3)
        ram_pct = float(vm.percent)
    else:  # pragma: no cover
        cpu = 0.0
        ram_total = 0.0
        ram_used = 0.0
        ram_pct = 0.0

    nvidia = _query_nvidia()
    if nvidia:
        name, util, used, total, temp = nvidia
        return HardwareSnapshot(
            cpu_percent=cpu,
            ram_percent=ram_pct,
            ram_used_gb=ram_used,
            ram_total_gb=ram_total,
            gpu_name=name,
            gpu_percent=util,
            vram_used_mb=used,
            vram_total_mb=total,
            gpu_temp_c=temp,
        )
    return HardwareSnapshot(
        cpu_percent=cpu,
        ram_percent=ram_pct,
        ram_used_gb=ram_used,
        ram_total_gb=ram_total,
        gpu_name=None,
        gpu_percent=None,
        vram_used_mb=None,
        vram_total_mb=None,
        gpu_temp_c=None,
    )
