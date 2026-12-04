"""Network scanner — passive WiFi scanning using system commands."""

import subprocess
import re
import platform
import json
from typing import List, Dict


def get_platform():
    return platform.system().lower()


def scan_networks() -> List[Dict]:
    """
    Scan for nearby WiFi networks using system commands.
    Returns a list of dicts with network info.
    Works on Linux (Kali) with nmcli/iwlist, and Windows with netsh.
    """
    sys_platform = get_platform()

    if sys_platform == "linux":
        return _scan_linux()
    elif sys_platform == "windows":
        return _scan_windows()
    else:
        return _mock_networks()


def _scan_linux() -> List[Dict]:
    """Use nmcli on Linux/Kali to scan networks."""
    networks = []
    try:
        result = subprocess.run(
            ["nmcli", "-t", "-f",
             "SSID,BSSID,MODE,CHAN,FREQ,RATE,SIGNAL,SECURITY,WPS,DEVICE",
             "dev", "wifi", "list", "--rescan", "yes"],
            capture_output=True, text=True, timeout=15
        )
        for line in result.stdout.strip().splitlines():
            parts = line.split(":")
            if len(parts) >= 8:
                ssid     = parts[0] or "<Hidden>"
                bssid    = parts[1]
                mode     = parts[2]
                channel  = parts[3]
                freq     = parts[4]
                signal   = parts[6]
                security = parts[7]

                sec_type, risk = _classify_security(security)
                networks.append({
                    "ssid":     ssid,
                    "bssid":    bssid,
                    "channel":  channel,
                    "freq":     freq,
                    "signal":   signal,
                    "security": sec_type,
                    "risk":     risk,
                    "wps":      _check_wps_flag(parts),
                })
    except (FileNotFoundError, subprocess.TimeoutExpired):
        # Fallback: try iwlist
        try:
            result = subprocess.run(
                ["sudo", "iwlist", "scan"],
                capture_output=True, text=True, timeout=15
            )
            networks = _parse_iwlist(result.stdout)
        except Exception:
            networks = _mock_networks()
    return networks


def _scan_windows() -> List[Dict]:
    """Use netsh on Windows for WiFi scanning."""
    networks = []
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True, text=True, timeout=10, encoding="utf-8", errors="ignore"
        )
        blocks = result.stdout.split("\n\n")
        for block in blocks:
            ssid_m    = re.search(r"SSID\s+\d+\s*:\s*(.+)", block)
            auth_m    = re.search(r"Authentication\s*:\s*(.+)", block)
            signal_m  = re.search(r"Signal\s*:\s*(\d+)%", block)
            channel_m = re.search(r"Channel\s*:\s*(\d+)", block)
            bssid_m   = re.search(
                r"BSSID\s+\d+\s*:\s*([0-9a-fA-F:]{17})", block)

            if ssid_m:
                ssid     = ssid_m.group(1).strip() or "<Hidden>"
                auth     = auth_m.group(1).strip() if auth_m else "Unknown"
                signal   = signal_m.group(1) if signal_m else "?"
                channel  = channel_m.group(1) if channel_m else "?"
                bssid    = bssid_m.group(1) if bssid_m else "??:??:??:??:??:??"

                sec_type, risk = _classify_security(auth)
                networks.append({
                    "ssid":     ssid,
                    "bssid":    bssid,
                    "channel":  channel,
                    "freq":     "",
                    "signal":   signal,
                    "security": sec_type,
                    "risk":     risk,
                    "wps":      False,
                })
    except Exception:
        networks = _mock_networks()
    return networks


def _parse_iwlist(output: str) -> List[Dict]:
    """Parse iwlist scan output."""
    networks = []
    cells = re.split(r"Cell \d+ - ", output)
    for cell in cells[1:]:
        ssid_m    = re.search(r'ESSID:"(.+?)"', cell)
        signal_m  = re.search(r"Signal level=(-?\d+)", cell)
        freq_m    = re.search(r"Frequency:([\d.]+ GHz)", cell)
        enc_m     = re.search(r"Encryption key:(on|off)", cell)
        wpa_m     = re.search(r"IE: (WPA\S*)", cell)
        bssid_m   = re.search(r"Address: ([0-9A-Fa-f:]{17})", cell)

        ssid    = ssid_m.group(1) if ssid_m else "<Hidden>"
        signal  = signal_m.group(1) if signal_m else "?"
        freq    = freq_m.group(1) if freq_m else "?"
        bssid   = bssid_m.group(1) if bssid_m else "?"
        enc     = enc_m.group(1) if enc_m else "off"
        wpa     = wpa_m.group(1) if wpa_m else None

        if enc == "off":
            security = "Open"
        elif wpa:
            security = wpa
        else:
            security = "WEP"

        sec_type, risk = _classify_security(security)
        networks.append({
            "ssid": ssid, "bssid": bssid,
            "channel": "?", "freq": freq, "signal": signal,
            "security": sec_type, "risk": risk, "wps": False,
        })
    return networks


def _classify_security(sec_str: str):
    """Return (display_name, risk_level) for a security string."""
    s = sec_str.upper()
    if "WPA3" in s:
        return "WPA3", "low"
    elif "WPA2" in s:
        return "WPA2", "medium"
    elif "WPA" in s:
        return "WPA", "high"
    elif "WEP" in s:
        return "WEP", "critical"
    elif "OPEN" in s or s == "" or "NONE" in s:
        return "Open", "critical"
    else:
        return sec_str[:20] or "Unknown", "medium"


def _check_wps_flag(parts: List[str]) -> bool:
    """Check if WPS is indicated in nmcli output parts."""
    if len(parts) > 8:
        return "Y" in parts[8].upper()
    return False


def _mock_networks() -> List[Dict]:
    """Return mock data when no real scanning is available."""
    return [
        {"ssid": "HomeWifi_5G",    "bssid": "AA:BB:CC:DD:EE:01",
         "channel": "6",  "freq": "5 GHz", "signal": "87",
         "security": "WPA3", "risk": "low",      "wps": False},
        {"ssid": "NeighborNet",    "bssid": "AA:BB:CC:DD:EE:02",
         "channel": "11", "freq": "2.4 GHz", "signal": "62",
         "security": "WPA2", "risk": "medium",   "wps": True},
        {"ssid": "OldRouter",      "bssid": "AA:BB:CC:DD:EE:03",
         "channel": "1",  "freq": "2.4 GHz", "signal": "45",
         "security": "WPA",  "risk": "high",     "wps": True},
        {"ssid": "CafeGuest",      "bssid": "AA:BB:CC:DD:EE:04",
         "channel": "3",  "freq": "2.4 GHz", "signal": "71",
         "security": "Open", "risk": "critical", "wps": False},
        {"ssid": "LegacyDevice",   "bssid": "AA:BB:CC:DD:EE:05",
         "channel": "9",  "freq": "2.4 GHz", "signal": "38",
         "security": "WEP",  "risk": "critical", "wps": False},
        {"ssid": "SecureOffice",   "bssid": "AA:BB:CC:DD:EE:06",
         "channel": "36", "freq": "5 GHz", "signal": "55",
         "security": "WPA2", "risk": "medium",   "wps": False},
        {"ssid": "<Hidden>",       "bssid": "AA:BB:CC:DD:EE:07",
         "channel": "6",  "freq": "2.4 GHz", "signal": "29",
         "security": "WPA2", "risk": "medium",   "wps": True},
    ]


def get_risk_color(risk: str) -> str:
    colors = {
        "low":      "#00FF9C",
        "medium":   "#FF8C00",
        "high":     "#FF3C5A",
        "critical": "#FF0033",
    }
    return colors.get(risk, "#7BA5CC")


def get_risk_score(networks: List[Dict]) -> int:
    """Compute an overall security score 0-100 for scanned networks."""
    if not networks:
        return 100
    weights = {"low": 0, "medium": 30, "high": 65, "critical": 100}
    avg = sum(weights.get(n["risk"], 50) for n in networks) / len(networks)
    return max(0, 100 - int(avg))
