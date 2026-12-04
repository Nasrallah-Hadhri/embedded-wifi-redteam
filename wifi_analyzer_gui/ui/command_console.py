"""Command Console Tab — WiFi Security Audit Dashboard
Runs whitelisted read-only system/Kali commands and streams output.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QPlainTextEdit, QComboBox, QSplitter,
    QScrollArea, QSizePolicy,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor

from core.command_runner import ALLOWED_COMMANDS, run_command_async
from ui.themes import PRIMARY_BTN, DANGER_BTN, TERMINAL_STYLE


# Human-readable labels for each command key
COMMAND_LABELS = {
    "iwconfig":         "iwconfig — WiFi interface info",
    "iwlist_scan":      "iwlist scan — Scan WiFi networks",
    "ip_addr":          "ip addr — Network interfaces",
    "ip_link":          "ip link — Link layer info",
    "ip_route":         "ip route — Routing table",
    "arp":              "arp -a — ARP table",
    "netstat":          "netstat -tuln — Listening ports",
    "ss":               "ss -tuln — Socket stats",
    "hostname":         "hostname — System hostname",
    "ifconfig":         "ifconfig — Interface config",
    "nmcli_dev":        "nmcli dev show — Device details",
    "nmcli_wifi":       "nmcli wifi list — WiFi scan (nmcli)",
    "ping_gw":          "ping 8.8.8.8 — Connectivity test",
    "nmap_local":       "nmap -sn — Local host discovery",
    "netsh_interfaces": "netsh — Interface list (Win)",
    "netsh_wifi":       "netsh wlan — WiFi networks (Win)",
    "netsh_profile":    "netsh profiles — Saved WiFi (Win)",
    "ipconfig":         "ipconfig /all — Full config (Win)",
    "arp_win":          "arp -a — ARP table (Win)",
    "netstat_win":      "netstat -an — Connections (Win)",
}

# Grouped for display
LINUX_CMDS = [
    "iwconfig", "iwlist_scan", "ip_addr", "ip_link", "ip_route",
    "arp", "netstat", "ss", "hostname", "ifconfig", "nmcli_dev",
    "nmcli_wifi", "ping_gw", "nmap_local",
]
WINDOWS_CMDS = [
    "netsh_interfaces", "netsh_wifi", "netsh_profile",
    "ipconfig", "arp_win", "netstat_win",
]


class _QuickBtn(QPushButton):
    def __init__(self, label, key, console):
        super().__init__(label)
        self.setStyleSheet("""
            QPushButton{background:#0D1626;border:1px solid #1A3A5C;
                color:#7BA5CC;padding:6px 12px;border-radius:5px;
                font-size:10px;text-align:left;}
            QPushButton:hover{background:#162840;border-color:#00D4FF;color:#00D4FF;}
            QPushButton:pressed{background:#00D4FF22;}
        """)
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(lambda: console.run_key(key))


class CommandConsoleTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = False
        self._init_ui()

    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Command Console")
        title.setStyleSheet("font-size:20px;font-weight:bold;color:#00D4FF;")
        hdr.addWidget(title)
        hdr.addStretch()
        warn = QLabel("Read-only • Passive commands only")
        warn.setStyleSheet(
            "color:#FF8C00;font-size:10px;"
            "background:rgba(255,140,0,0.1);"
            "border:1px solid #FF8C0055;border-radius:4px;"
            "padding:3px 10px;")
        hdr.addWidget(warn)
        root.addLayout(hdr)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("QSplitter::handle{background:#1A3A5C;width:2px;}")

        # ── Left: command picker ─────────────────────────────────────────────
        left = QWidget(); left.setStyleSheet("background:transparent;")
        ll = QVBoxLayout(left); ll.setContentsMargins(0,0,10,0); ll.setSpacing(8)

        ll.addWidget(self._section("LINUX / KALI"))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            "QScrollArea{border:none;background:transparent;}"
            "QScrollBar:vertical{background:#060B14;width:6px;}"
            "QScrollBar::handle:vertical{background:#1A3A5C;border-radius:3px;}"
            "QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}")
        inner = QWidget(); inner.setStyleSheet("background:transparent;")
        il = QVBoxLayout(inner); il.setContentsMargins(0,0,0,0); il.setSpacing(4)
        for key in LINUX_CMDS:
            label = COMMAND_LABELS.get(key, key)
            il.addWidget(_QuickBtn(label, key, self))
        il.addStretch()
        scroll.setWidget(inner)
        ll.addWidget(scroll)

        ll.addWidget(self._section("WINDOWS"))
        for key in WINDOWS_CMDS:
            label = COMMAND_LABELS.get(key, key)
            ll.addWidget(_QuickBtn(label, key, self))

        left.setFixedWidth(260)
        splitter.addWidget(left)

        # ── Right: terminal + controls ───────────────────────────────────────
        right = QWidget(); right.setStyleSheet("background:transparent;")
        rl = QVBoxLayout(right); rl.setContentsMargins(8,0,0,0); rl.setSpacing(8)

        # Command selector + run
        sel_row = QHBoxLayout()
        sel_row.addWidget(QLabel("Command:"))
        self._combo = QComboBox()
        for key in list(LINUX_CMDS) + list(WINDOWS_CMDS):
            self._combo.addItem(COMMAND_LABELS.get(key, key), key)
        self._combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        sel_row.addWidget(self._combo, 1)

        self._run_btn = QPushButton("  ▶  Run")
        self._run_btn.setStyleSheet(PRIMARY_BTN)
        self._run_btn.clicked.connect(self._run_selected)
        sel_row.addWidget(self._run_btn)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.clicked.connect(self._clear)
        sel_row.addWidget(self._clear_btn)
        rl.addLayout(sel_row)

        # Terminal
        self._terminal = QPlainTextEdit()
        self._terminal.setReadOnly(True)
        self._terminal.setObjectName("Terminal")
        self._terminal.setStyleSheet(TERMINAL_STYLE)
        font = QFont("Consolas", 10)
        self._terminal.setFont(font)
        rl.addWidget(self._terminal, 1)

        # Status bar
        self._status = QLabel("Select a command and click Run, or click a quick button on the left.")
        self._status.setStyleSheet("color:#7BA5CC;font-size:10px;")
        rl.addWidget(self._status)

        splitter.addWidget(right)
        splitter.setSizes([260, 700])
        root.addWidget(splitter, 1)

        # Disclaimer
        disc = QFrame()
        disc.setStyleSheet("""
            QFrame{background:rgba(168,85,247,0.07);
                   border:1px solid rgba(168,85,247,0.25);border-radius:8px;}
        """)
        dl = QHBoxLayout(disc); dl.setContentsMargins(14,8,14,8)
        dlbl = QLabel(
            "🔒  All commands are read-only and passive. "
            "No packet injection, no offensive operations, no credential capture. "
            "This console is for audit and diagnostic purposes only.")
        dlbl.setStyleSheet("color:#A855F7;font-size:10px;background:transparent;")
        dlbl.setWordWrap(True)
        dl.addWidget(dlbl)
        root.addWidget(disc)

    def _section(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet(
            "color:#3D6080;font-size:9px;font-weight:bold;"
            "letter-spacing:2px;padding:4px 0 2px 0;")
        return lbl

    def run_key(self, key):
        """Called by quick-button or combo run."""
        if self._running:
            self._terminal.appendPlainText("[!] A command is already running.")
            return
        self._running = True
        self._run_btn.setEnabled(False)
        self._status.setText(f"Running: {COMMAND_LABELS.get(key, key)} …")

        label = COMMAND_LABELS.get(key, key)
        self._terminal.appendPlainText(f"\n{'─'*60}")
        self._terminal.appendPlainText(f"  {label}")
        self._terminal.appendPlainText(f"{'─'*60}")

        def _output(line):
            self._terminal.appendPlainText(line)
            # Auto-scroll
            sb = self._terminal.verticalScrollBar()
            sb.setValue(sb.maximum())

        def _done(result):
            self._running = False
            self._run_btn.setEnabled(True)
            if result.get("error"):
                self._status.setText(f"Error: {result['error']}")
            else:
                self._status.setText(f"✓ Done — {label}")

        run_command_async(key, _output, _done)

    def _run_selected(self):
        key = self._combo.currentData()
        if key:
            self.run_key(key)

    def _clear(self):
        self._terminal.clear()
        self._status.setText("Terminal cleared.")
