"""
Process enumeration and management utilities.
"""

from typing import List
import psutil

from ..models.process_info import ProcessInfo
from ..constants import AppConfig


class ProcessManager:
    """Manager for process enumeration and information retrieval."""

    @staticmethod
    def enumerate_processes() -> List[ProcessInfo]:
        """
        Enumerate all running processes.

        Returns:
            List of ProcessInfo objects sorted by name then PID.

        Raises:
            psutil.Error: If process enumeration fails.
        """
        processes = []

        for proc in psutil.process_iter(
            attrs=AppConfig.PROCESS_ATTRS, ad_value=None
        ):
            try:
                info = proc.info
                pid = info["pid"]
                name = info["name"] or "Unknown"
                username = info["username"] or "N/A"
                status = info["status"] or "unknown"
                memory_info = info["memory_info"]
                exe_path = info["exe"]

                memory_mb = 0.0
                if memory_info:
                    memory_mb = memory_info.rss / (1024 * 1024)

                processes.append(
                    ProcessInfo(
                        pid=pid,
                        name=name,
                        user=username,
                        status=status,
                        memory_mb=memory_mb,
                        exe_path=exe_path,
                    )
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                # Process disappeared or access denied - skip it
                continue
            except Exception:
                # Other errors - skip this process
                continue

        # Sort by name (case-insensitive), then PID
        processes.sort(key=lambda p: (p.display_name.lower(), p.pid))
        return processes




