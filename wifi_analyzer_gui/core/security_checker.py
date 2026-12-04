"""
Security Checker — WiFi Security Audit Dashboard
================================================
Analyses scanned network data and produces structured security findings
with risk levels, recommendations, and scores.
"""

from typing import List, Dict, Any
from core.network_scanner import get_risk_color


# ── Finding risk levels ───────────────────────────────────────────────────────
RISK_CRITICAL = "CRITICAL"
RISK_HIGH     = "HIGH"
RISK_MEDIUM   = "MEDIUM"
RISK_LOW      = "LOW"
RISK_INFO     = "INFO"


def _make_finding(title: str, risk: str, detail: str, recommendation: str,
                  affected: str = "") -> Dict:
    return {
        "title": title,
        "risk": risk,
        "detail": detail,
        "recommendation": recommendation,
        "affected": affected,
    }


# ── Core analysis functions ───────────────────────────────────────────────────

def check_open_networks(networks: List[Dict]) -> List[Dict]:
    findings = []
    open_nets = [n for n in networks if n.get("security", "").lower() in ("open", "")]
    for n in open_nets:
        findings.append(_make_finding(
            title="Open (Unencrypted) Network Detected",
            risk=RISK_CRITICAL,
            detail=f"Network '{n['ssid']}' has NO encryption. All traffic is visible in plaintext to any nearby observer.",
            recommendation="Never transmit sensitive data on open networks. Use VPN if required. Avoid connecting unless absolutely necessary.",
            affected=n["ssid"],
        ))
    return findings


def check_wep_networks(networks: List[Dict]) -> List[Dict]:
    findings = []
    wep_nets = [n for n in networks if "wep" in n.get("security", "").lower()]
    for n in wep_nets:
        findings.append(_make_finding(
            title="WEP Encryption Detected (Broken Protocol)",
            risk=RISK_CRITICAL,
            detail=f"Network '{n['ssid']}' uses WEP which was broken in 2001. It can be cracked in minutes with freely available tools.",
            recommendation="Immediately upgrade to WPA2-AES or WPA3. WEP provides no real security.",
            affected=n["ssid"],
        ))
    return findings


def check_wps_enabled(networks: List[Dict]) -> List[Dict]:
    findings = []
    wps_nets = [n for n in networks if n.get("wps")]
    for n in wps_nets:
        findings.append(_make_finding(
            title="WPS Enabled — PIN Attack Risk",
            risk=RISK_HIGH,
            detail=f"'{n['ssid']}' has WPS enabled. The WPS PIN (8 digits) can be brute-forced in ~4 hours due to a design flaw (Reaver/Bully attack).",
            recommendation="Disable WPS in your router admin panel. If your router doesn't allow disabling WPS, consider replacing it.",
            affected=n["ssid"],
        ))
    return findings


def check_wpa_legacy(networks: List[Dict]) -> List[Dict]:
    findings = []
    wpa_nets = [n for n in networks if n.get("security", "").upper() == "WPA"
                and "wpa2" not in n.get("security", "").lower()]
    for n in wpa_nets:
        findings.append(_make_finding(
            title="Legacy WPA (TKIP) Network",
            risk=RISK_HIGH,
            detail=f"'{n['ssid']}' uses WPA-TKIP. TKIP has known vulnerabilities and is deprecated. It's significantly weaker than WPA2-CCMP.",
            recommendation="Upgrade router firmware and change security mode to WPA2-AES or WPA3.",
            affected=n["ssid"],
        ))
    return findings


def check_wpa2_only(networks: List[Dict]) -> List[Dict]:
    """Warn about WPA2 networks (not critical, but recommend upgrade to WPA3)."""
    findings = []
    wpa2_nets = [n for n in networks if n.get("security", "").upper() == "WPA2"]
    if wpa2_nets:
        ssids = ", ".join(n["ssid"] for n in wpa2_nets[:3])
        findings.append(_make_finding(
            title="WPA2 Networks Present — Consider WPA3 Upgrade",
            risk=RISK_MEDIUM,
            detail=f"WPA2 is still considered secure when properly configured, but WPA3 is the current standard. Affected: {ssids}",
            recommendation="If your router supports WPA3, enable it. WPA3 is resistant to offline dictionary attacks.",
            affected=ssids,
        ))
    return findings


def check_hidden_ssids(networks: List[Dict]) -> List[Dict]:
    findings = []
    hidden = [n for n in networks if "<hidden>" in n.get("ssid", "").lower()
              or n.get("ssid", "").strip() == ""]
    if hidden:
        findings.append(_make_finding(
            title="Hidden SSID(s) Detected",
            risk=RISK_LOW,
            detail=f"{len(hidden)} hidden network(s) found. Hidden SSIDs provide security through obscurity — devices still broadcast the SSID when connecting.",
            recommendation="Do not rely on hidden SSIDs for security. Use WPA3 with strong passwords instead.",
            affected=f"{len(hidden)} network(s)",
        ))
    return findings


def check_signal_overlap(networks: List[Dict]) -> List[Dict]:
    """Check for channel congestion (many networks on same channel)."""
    findings = []
    channel_counts: Dict[str, int] = {}
    for n in networks:
        ch = n.get("channel", "?")
        channel_counts[ch] = channel_counts.get(ch, 0) + 1

    congested = {ch: cnt for ch, cnt in channel_counts.items() if cnt >= 3 and ch != "?"}
    if congested:
        details = ", ".join(f"Ch {ch}: {cnt} networks" for ch, cnt in congested.items())
        findings.append(_make_finding(
            title="Channel Congestion Detected",
            risk=RISK_INFO,
            detail=f"High network density on same channels: {details}. This causes interference and degrades performance.",
            recommendation="Switch to a less congested channel (1, 6, or 11 for 2.4GHz; any DFS channel for 5GHz).",
            affected=details,
        ))
    return findings


def check_no_wpa3(networks: List[Dict]) -> List[Dict]:
    """Warn if no WPA3 networks are present in environment."""
    findings = []
    has_wpa3 = any("wpa3" in n.get("security", "").lower() for n in networks)
    if networks and not has_wpa3:
        findings.append(_make_finding(
            title="No WPA3 Networks in Environment",
            risk=RISK_INFO,
            detail="None of the detected networks use WPA3. WPA3 provides stronger protection against offline attacks and uses Simultaneous Authentication of Equals (SAE).",
            recommendation="Consider upgrading your router to support WPA3. Most routers from 2019 onwards support it.",
            affected="All networks",
        ))
    return findings


def check_high_risk_signals(networks: List[Dict]) -> List[Dict]:
    """Flag strong-signal high-risk networks (more likely to be connected to)."""
    findings = []
    dangerous = [
        n for n in networks
        if n.get("risk") in ("critical", "high")
        and int(n.get("signal", 0)) >= 60
    ]
    for n in dangerous:
        findings.append(_make_finding(
            title=f"Strong-Signal High-Risk Network",
            risk=RISK_HIGH,
            detail=f"'{n['ssid']}' has {n['security']} encryption with {n['signal']}% signal strength — users are likely connecting to it.",
            recommendation="Alert users. If this is your network, upgrade security immediately.",
            affected=n["ssid"],
        ))
    return findings


# ── Main analysis entry point ─────────────────────────────────────────────────

def run_full_audit(networks: List[Dict]) -> Dict[str, Any]:
    """
    Run all security checks against a list of scanned networks.
    Returns a dict with findings list and summary statistics.
    """
    all_findings: List[Dict] = []

    all_findings.extend(check_open_networks(networks))
    all_findings.extend(check_wep_networks(networks))
    all_findings.extend(check_wps_enabled(networks))
    all_findings.extend(check_wpa_legacy(networks))
    all_findings.extend(check_high_risk_signals(networks))
    all_findings.extend(check_wpa2_only(networks))
    all_findings.extend(check_hidden_ssids(networks))
    all_findings.extend(check_signal_overlap(networks))
    all_findings.extend(check_no_wpa3(networks))

    # Count by risk level
    counts = {RISK_CRITICAL: 0, RISK_HIGH: 0, RISK_MEDIUM: 0, RISK_LOW: 0, RISK_INFO: 0}
    for f in all_findings:
        counts[f["risk"]] = counts.get(f["risk"], 0) + 1

    # Compute overall risk score (0 = safest, 100 = worst)
    severity_weights = {
        RISK_CRITICAL: 35,
        RISK_HIGH:     20,
        RISK_MEDIUM:   10,
        RISK_LOW:       3,
        RISK_INFO:      0,
    }
    raw_score = sum(severity_weights[f["risk"]] for f in all_findings)
    risk_score = min(100, raw_score)
    security_score = max(0, 100 - risk_score)

    if security_score >= 80:
        overall_rating = "SECURE"
        rating_color = "#00FF9C"
    elif security_score >= 50:
        overall_rating = "AT RISK"
        rating_color = "#FF8C00"
    else:
        overall_rating = "CRITICAL"
        rating_color = "#FF3C5A"

    return {
        "findings": all_findings,
        "counts": counts,
        "security_score": security_score,
        "overall_rating": overall_rating,
        "rating_color": rating_color,
        "network_count": len(networks),
    }


def get_finding_color(risk: str) -> str:
    colors = {
        RISK_CRITICAL: "#FF0033",
        RISK_HIGH:     "#FF3C5A",
        RISK_MEDIUM:   "#FF8C00",
        RISK_LOW:      "#FFD700",
        RISK_INFO:     "#00D4FF",
    }
    return colors.get(risk, "#7BA5CC")
