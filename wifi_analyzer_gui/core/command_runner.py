"""
Command Runner — WiFi Security Audit Dashboard
==============================================
Safely executes read-only system commands (no offensive operations).
Supports Kali Linux and Windows fallbacks.
"""

import subprocess
import platform
import threading
from typing import Callable, Optional

# ── Allowed commands whitelist ────────────────────────────────────────────────
# Only passive/read-only commands are permitted.
ALLOWED_COMMANDS = {
    # Network information
    "iwconfig":        ["iwconfig"],
    "iwlist_scan":     ["iwlist", "scan"],
    "ip_addr":         ["ip", "addr"],
    "ip_link":         ["ip", "link"],
    "ip_route":        ["ip", "route"],
    "arp":             ["arp", "-a"],
    "netstat":         ["netstat", "-tuln"],
    "ss":              ["ss", "-tuln"],
    "hostname":        ["hostname"],
    "ifconfig":        ["ifconfig"],
    "nmcli_dev":       ["nmcli", "dev", "show"],
    "nmcli_wifi":      ["nmcli", "-t", "-f", "SSID,BSSID,CHAN,SIGNAL,SECURITY,RATE", "dev", "wifi", "list"],
    "ping_gw":         ["ping", "-c", "3", "8.8.8.8"],
    "nmap_local":      ["nmap", "-sn", "192.168.1.0/24"],
    # Windows equivalents
    "netsh_interfaces":["netsh", "interface", "show", "interface"],
    "netsh_wifi":      ["netsh", "wlan", "show", "networks", "mode=bssid"],
    "netsh_profile":   ["netsh", "wlan", "show", "profiles"],
    "ipconfig":        ["ipconfig", "/all"],
    "arp_win":         ["arp", "-a"],
    "netstat_win":     ["netstat", "-an"],
}

IS_LINUX = platform.system().lower() == "linux"
IS_WINDOWS = platform.system().lower() == "windows"


def run_command(
    command_key: str,
    timeout: int = 15,
    progress_cb: Optional[Callable[[str], None]] = None,
) -> dict:
    """
    Run a whitelisted command and return result dict:
    {
        "success": bool,
        "stdout": str,
        "stderr": str,
        "command": str,
        "error": str
    }
    """
    if command_key not in ALLOWED_COMMANDS:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "command": command_key,
            "error": f"Command '{command_key}' is not in the allowed list.",
        }

    cmd = ALLOWED_COMMANDS[command_key]

    try:
        if progress_cb:
            progress_cb(f"$ {' '.join(cmd)}")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="ignore",
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": " ".join(cmd),
            "error": "",
        }
    except FileNotFoundError:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "command": " ".join(cmd),
            "error": f"Command not found: {cmd[0]}. Is it installed?",
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "command": " ".join(cmd),
            "error": f"Command timed out after {timeout}s.",
        }
    except PermissionError:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "command": " ".join(cmd),
            "error": "Permission denied. Try running with sudo.",
        }
    except Exception as exc:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "command": " ".join(cmd),
            "error": str(exc),
        }


def run_command_async(
    command_key: str,
    output_cb: Callable[[str], None],
    done_cb: Optional[Callable[[dict], None]] = None,
    timeout: int = 20,
):
    """Run a command in a background thread, streaming output line by line."""

    def _worker():
        cmd = ALLOWED_COMMANDS.get(command_key)
        if not cmd:
            output_cb(f"[ERROR] Unknown command: {command_key}")
            if done_cb:
                done_cb({"success": False, "error": "Unknown command"})
            return

        output_cb(f"$ {' '.join(cmd)}\n")
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="ignore",
            )
            stdout, stderr = proc.communicate(timeout=timeout)
            for line in stdout.splitlines():
                output_cb(line)
            if stderr.strip():
                output_cb(f"[STDERR] {stderr.strip()}")
            result = {
                "success": proc.returncode == 0,
                "stdout": stdout,
                "stderr": stderr,
                "command": " ".join(cmd),
                "error": "",
            }
        except FileNotFoundError:
            msg = f"[ERROR] Not found: {cmd[0]}"
            output_cb(msg)
            result = {"success": False, "error": msg, "stdout": "", "stderr": ""}
        except subprocess.TimeoutExpired:
            proc.kill()
            msg = f"[ERROR] Timed out after {timeout}s"
            output_cb(msg)
            result = {"success": False, "error": msg, "stdout": "", "stderr": ""}
        except Exception as exc:
            msg = f"[ERROR] {exc}"
            output_cb(msg)
            result = {"success": False, "error": msg, "stdout": "", "stderr": ""}

        output_cb("\n[Done]")
        if done_cb:
            done_cb(result)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    return t


def get_interface_info() -> dict:
    """Get the current network interface info. Cross-platform."""
    if IS_LINUX:
        r = run_command("ip_addr")
        return {"raw": r["stdout"] or r["error"], "platform": "linux"}
    elif IS_WINDOWS:
        r = run_command("ipconfig")
        return {"raw": r["stdout"] or r["error"], "platform": "windows"}
    return {"raw": "Platform not supported.", "platform": "other"}


def get_arp_table() -> str:
    """Return the ARP table as a string."""
    r = run_command("arp")
    return r["stdout"] or r["error"]


def get_active_connections() -> str:
    """Return active network connections."""
    key = "ss" if IS_LINUX else "netstat_win"
    r = run_command(key)
    return r["stdout"] or r["error"]


def get_wifi_info() -> str:
    """Return WiFi interface config."""
    if IS_LINUX:
        r = run_command("iwconfig")
        return r["stdout"] or r["error"]
    elif IS_WINDOWS:
        r = run_command("netsh_wifi")
        return r["stdout"] or r["error"]
    return "Not available on this platform."
