"""
Process termination handling utilities.
"""

from typing import Dict, List, Tuple
import psutil

from ..constants import AppConfig


class TerminationHandler:
    """Handler for process termination with graceful-then-force approach."""

    @staticmethod
    def terminate_pids(pids: List[int]) -> Dict[int, Tuple[bool, str]]:
        """
        Terminate processes with graceful-then-force approach.

        Performs graceful termination first (terminate signal), then force
        kill if the process doesn't exit within the timeout period.

        Args:
            pids: List of process IDs to terminate.

        Returns:
            Dictionary mapping PID to (success, message) tuple.
        """
        results: Dict[int, Tuple[bool, str]] = {}
        timeout = AppConfig.TERMINATION_TIMEOUT_SECONDS
        wait_timeout = AppConfig.TERMINATION_WAIT_TIMEOUT_SECONDS

        for pid in pids:
            try:
                proc = psutil.Process(pid)
                status = proc.status()

                # Check if already dead or zombie
                if status == psutil.STATUS_ZOMBIE or not proc.is_running():
                    results[pid] = (True, "Already exited")
                    continue

                # Try graceful termination
                proc.terminate()
                try:
                    proc.wait(timeout=wait_timeout)
                    results[pid] = (True, "Terminated gracefully")
                    continue
                except psutil.TimeoutExpired:
                    pass

                # Force kill if still alive
                if proc.is_running():
                    proc.kill()
                    try:
                        proc.wait(timeout=wait_timeout)
                        results[pid] = (True, "Force killed")
                    except psutil.TimeoutExpired:
                        results[pid] = (False, "Failed to terminate (timeout)")

            except psutil.NoSuchProcess:
                results[pid] = (True, "Process not found (already exited)")
            except psutil.AccessDenied:
                results[pid] = (
                    False,
                    "Access denied (elevated rights may be required)",
                )
            except Exception as e:
                results[pid] = (False, f"Error: {str(e)}")

        return results




