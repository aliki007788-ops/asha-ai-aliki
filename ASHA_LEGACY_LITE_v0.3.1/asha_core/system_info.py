# -*- coding: utf-8 -*-
"""Small, dependency-free host resource inspection for ASHA."""
from __future__ import print_function

import os
import platform
import shutil
import sys


def _memory_info():
    if os.name == "nt":
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return {
                    "total_ram_mb": int(status.ullTotalPhys / 1048576),
                    "available_ram_mb": int(status.ullAvailPhys / 1048576),
                    "memory_load_percent": int(status.dwMemoryLoad),
                }
        except Exception:
            pass
    try:
        page_size = os.sysconf("SC_PAGE_SIZE")
        total = os.sysconf("SC_PHYS_PAGES") * page_size
        available = os.sysconf("SC_AVPHYS_PAGES") * page_size
        return {
            "total_ram_mb": int(total / 1048576),
            "available_ram_mb": int(available / 1048576),
            "memory_load_percent": int((total - available) * 100 / max(1, total)),
        }
    except (AttributeError, ValueError, OSError):
        return {"total_ram_mb": None, "available_ram_mb": None, "memory_load_percent": None}


def get_system_profile(base_dir=None):
    """Return best-effort system facts; no WMI, subprocess or network required."""
    info = {
        "os": platform.platform(),
        "os_name": platform.system(),
        "os_release": platform.release(),
        "architecture": platform.architecture()[0],
        "cpu": platform.processor() or os.environ.get("PROCESSOR_IDENTIFIER", "unknown"),
        "python_version": platform.python_version(),
    }
    info.update(_memory_info())
    if base_dir:
        try:
            usage = shutil.disk_usage(os.path.abspath(base_dir))
            info["disk_free_mb"] = int(usage.free / 1048576)
            info["disk_total_mb"] = int(usage.total / 1048576)
        except (OSError, AttributeError):
            info["disk_free_mb"] = None
            info["disk_total_mb"] = None
    info["python_bits"] = 64 if sys.maxsize > 2 ** 32 else 32
    return info
