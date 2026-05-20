"""Hardware introspection: CPU / GPU / RAM / VRAM usage."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class HardwareSnapshot:
    cpu_percent: float
    ram_percent: float
    ram_used_mb: int
    ram_total_mb: int
    gpu_name: str | None = None
    gpu_percent: float | None = None
    vram_used_mb: int | None = None
    vram_total_mb: int | None = None
    gpu_temp_c: float | None = None


def _cpu_ram() -> HardwareSnapshot:
    try:
        import psutil
    except ImportError:
        return HardwareSnapshot(0.0, 0.0, 0, 0)
    vm = psutil.virtual_memory()
    return HardwareSnapshot(
        cpu_percent=float(psutil.cpu_percent(interval=None)),
        ram_percent=float(vm.percent),
        ram_used_mb=int(vm.used / 1024 / 1024),
        ram_total_mb=int(vm.total / 1024 / 1024),
    )


def _try_nvml(snap: HardwareSnapshot) -> HardwareSnapshot:
    try:
        import pynvml  # type: ignore

        pynvml.nvmlInit()
        h = pynvml.nvmlDeviceGetHandleByIndex(0)
        name = pynvml.nvmlDeviceGetName(h)
        if isinstance(name, bytes):
            name = name.decode("utf-8", errors="ignore")
        util = pynvml.nvmlDeviceGetUtilizationRates(h)
        mem = pynvml.nvmlDeviceGetMemoryInfo(h)
        try:
            temp = float(pynvml.nvmlDeviceGetTemperature(h, pynvml.NVML_TEMPERATURE_GPU))
        except pynvml.NVMLError:
            temp = None
        snap.gpu_name = str(name)
        snap.gpu_percent = float(util.gpu)
        snap.vram_used_mb = int(mem.used / 1024 / 1024)
        snap.vram_total_mb = int(mem.total / 1024 / 1024)
        snap.gpu_temp_c = temp
        pynvml.nvmlShutdown()
    except Exception:
        # pynvml not installed or no NVIDIA GPU -> leave fields None.
        pass
    return snap


def snapshot() -> HardwareSnapshot:
    return _try_nvml(_cpu_ram())
