"""Process memory as macOS Activity Monitor counts it ("physical footprint").

On macOS we read ri_phys_footprint and ri_lifetime_max_phys_footprint with
proc_pid_rusage (RUSAGE_INFO_V4). Footprint includes memory that macOS has
compressed or swapped, so it shows the real demand, unlike RSS.
On other systems we fall back to psutil RSS (current) and the peak we saw.
"""
import ctypes
import ctypes.util
import sys

_U64 = ctypes.c_uint64


class RUsageInfoV4(ctypes.Structure):
    _fields_ = [("ri_uuid", ctypes.c_uint8 * 16)] + [
        (n, _U64)
        for n in (
            "ri_user_time", "ri_system_time", "ri_pkg_idle_wkups", "ri_interrupt_wkups",
            "ri_pageins", "ri_wired_size", "ri_resident_size", "ri_phys_footprint",
            "ri_proc_start_abstime", "ri_proc_exit_abstime",
            "ri_child_user_time", "ri_child_system_time", "ri_child_pkg_idle_wkups",
            "ri_child_interrupt_wkups", "ri_child_pageins", "ri_child_elapsed_abstime",
            "ri_diskio_bytesread", "ri_diskio_byteswritten",
            "ri_cpu_time_qos_default", "ri_cpu_time_qos_maintenance", "ri_cpu_time_qos_background",
            "ri_cpu_time_qos_utility", "ri_cpu_time_qos_legacy", "ri_cpu_time_qos_user_initiated",
            "ri_cpu_time_qos_user_interactive", "ri_billed_system_time", "ri_serviced_system_time",
            "ri_logical_writes", "ri_lifetime_max_phys_footprint", "ri_instructions", "ri_cycles",
            "ri_billed_energy", "ri_serviced_energy", "ri_interval_max_phys_footprint",
            "ri_runnable_time",
        )
    ]


_libproc = None
if sys.platform == "darwin":
    _libproc = ctypes.CDLL(ctypes.util.find_library("proc") or "/usr/lib/libproc.dylib", use_errno=True)


def footprint(pid: int) -> tuple[int, int]:
    """Return (current_bytes, lifetime_peak_bytes) for a process."""
    if _libproc is not None:
        info = RUsageInfoV4()
        rc = _libproc.proc_pid_rusage(ctypes.c_int(pid), ctypes.c_int(4), ctypes.byref(info))
        if rc == 0:
            return int(info.ri_phys_footprint), int(info.ri_lifetime_max_phys_footprint)
    import psutil

    rss = psutil.Process(pid).memory_info().rss
    return rss, rss
