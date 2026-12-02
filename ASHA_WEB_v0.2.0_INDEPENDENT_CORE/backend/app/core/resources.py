from __future__ import annotations

import ctypes
import os
import platform


def _available_memory_mb() -> int | None:
    if os.name == "nt":
        try:
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return int(status.ullAvailPhys / (1024 * 1024))
        except Exception:
            return None
    try:
        with open("/proc/meminfo", "r", encoding="ascii") as handle:
            for line in handle:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) // 1024
    except (OSError, ValueError):
        pass
    try:
        pages = os.sysconf("SC_AVPHYS_PAGES")
        page_size = os.sysconf("SC_PAGE_SIZE")
        return int((pages * page_size) / (1024 * 1024))
    except (ValueError, OSError, AttributeError):
        return None


def runtime_resources() -> dict:
    cores = os.cpu_count() or 1
    available_mb = _available_memory_mb()
    configured = os.getenv("ASHA_RESOURCE_PROFILE", "auto").strip().lower()
    if configured in {"low", "low-memory", "conservative"}:
        profile = "conservative"
    elif configured in {"high", "performance", "advanced"}:
        profile = "performance"
    elif available_mb is not None and (available_mb < 1800 or cores <= 2):
        profile = "conservative"
    else:
        profile = "balanced"
    context_limit = 8 if profile == "conservative" else (28 if profile == "performance" else 18)
    return {
        "profile": profile,
        "cpu_cores": cores,
        "available_memory_mb": available_mb,
        "context_message_limit": context_limit,
        "recommended_parallel_jobs": 1 if profile == "conservative" else (4 if profile == "performance" else 2),
        "parallel_limit_enforced": False,
        "platform": platform.system().lower(),
        "source": "host-os",
    }
