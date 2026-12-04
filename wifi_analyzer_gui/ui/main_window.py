"""Main Window — WiFi Security Audit Dashboard"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame, QSizePolicy,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from ui.themes import MAIN_STYLE, SIDEBAR_STYLE

# ── Existing tabs ──────────────────────────────────────────────────────────────
from ui.dashboard import DashboardTab
from ui.auth_attacks import AuthAttacksTab
from ui.mitm_attacks import MITMAttacksTab
from ui.disruption import DisruptionTab
from ui.config_attacks import ConfigAttacksTab
from ui.sniffing import SniffingTab
from ui.social_eng import SocialEngTab

# ── New audit tabs ─────────────────────────────────────────────────────────────
from ui.security_check import SecurityCheckTab
from ui.traffic_viewer import TrafficViewerTab
from ui.report_tab import ReportTab
from ui.command_console import CommandConsoleTab


NAV_SECTIONS = [
    # (section_label, [(button_text, widget_class)])
    ("OVERVIEW", [
        ("🏠  Dashboard & Scanner", DashboardTab),
    ]),
    ("AUDIT TOOLS", [
        ("🔐  Security Check",      SecurityCheckTab),
        ("📡  Traffic Viewer",      TrafficViewerTab),
        ("📄  Report Generator",    ReportTab),
        ("⌨   Command Console",    CommandConsoleTab),
    ]),
    ("EDUCATION", [
        ("🔑  Auth Attacks",        AuthAttacksTab),
        ("👥  MITM / Evil Twin",    MITMAttacksTab),
        ("📵  Deauth / Disruption", DisruptionTab),
        ("⚙   Router Config",      ConfigAttacksTab),
        ("🕵   Traffic Sniffing",   SniffingTab),
        ("🎭  Social Engineering",  SocialEngTab),
    ]),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WiFi Security Audit Dashboard")
        self.resize(1200, 780)
        self.setMinimumSize(900, 600)
        self.setStyleSheet(MAIN_STYLE)
        self._nav_btns = []
        self._stack = QStackedWidget()
        self._init_ui()

    # ── UI construction ──────────────────────────────────────────────────────

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_lay = QHBoxLayout(central)
        main_lay.setContentsMargins(0, 0, 0, 0)
        main_lay.setSpacing(0)

        sidebar = self._build_sidebar()
        main_lay.addWidget(sidebar)
        main_lay.addWidget(self._stack, 1)

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)
        sidebar.setStyleSheet(SIDEBAR_STYLE)

        lay = QVBoxLayout(sidebar)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # ── Logo ──────────────────────────────────────────────────────────
        logo_frame = QFrame()
        logo_frame.setStyleSheet("""
            QFrame { background: #060B14;
                     border-bottom: 1px solid #1A3A5C; }
        """)
        logo_lay = QVBoxLayout(logo_frame)
        logo_lay.setContentsMargins(20, 18, 20, 18)
        logo_lay.setSpacing(2)

        logo_top = QLabel("🛡️  WIFI AUDIT")
        logo_top.setStyleSheet(
            "font-size:15px;font-weight:bold;color:#00D4FF;"
            "letter-spacing:2px;background:transparent;")
        logo_sub = QLabel("Security Dashboard")
        logo_sub.setStyleSheet(
            "font-size:9px;color:#3D6080;letter-spacing:1px;background:transparent;")

        logo_lay.addWidget(logo_top)
        logo_lay.addWidget(logo_sub)
        lay.addWidget(logo_frame)

        # ── Navigation sections ───────────────────────────────────────────
        nav_scroll = QWidget()
        nav_scroll.setStyleSheet("background:transparent;")
        nav_lay = QVBoxLayout(nav_scroll)
        nav_lay.setContentsMargins(0, 12, 0, 12)
        nav_lay.setSpacing(0)

        first_btn = None
        for section_label, items in NAV_SECTIONS:
            # Section header
            sec = QLabel(section_label)
            sec.setStyleSheet("""
                color:#3D6080;font-size:8px;font-weight:bold;
                letter-spacing:2px;padding:14px 20px 4px 20px;
                background:transparent;
            """)
            nav_lay.addWidget(sec)

            for text, widget_cls in items:
                widget_instance = widget_cls()
                idx = self._stack.addWidget(widget_instance)

                btn = QPushButton(text)
                btn.setObjectName("NavBtn")
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(
                    lambda _, i=idx, b=btn: self._switch_tab(i, b))

                nav_lay.addWidget(btn)
                self._nav_btns.append(btn)

                if first_btn is None:
                    first_btn = btn

        nav_lay.addStretch()
        lay.addWidget(nav_scroll, 1)

        # ── Footer ────────────────────────────────────────────────────────
        footer = QFrame()
        footer.setStyleSheet("""
            QFrame { background:#060B14;
                     border-top:1px solid #1A3A5C; }
        """)
        foot_lay = QVBoxLayout(footer)
        foot_lay.setContentsMargins(20, 12, 20, 12)
        foot_lay.setSpacing(2)

        edu = QLabel("⚠  Educational Use Only")
        edu.setStyleSheet(
            "color:#FF3C5A;font-size:9px;font-weight:bold;background:transparent;")
        ver = QLabel("v2.0 — Passive Audit Mode")
        ver.setStyleSheet(
            "color:#3D6080;font-size:8px;background:transparent;")
        foot_lay.addWidget(edu)
        foot_lay.addWidget(ver)
        lay.addWidget(footer)

        # Activate first button
        if first_btn:
            self._switch_tab(0, first_btn)

        return sidebar

    # ── Tab switching ─────────────────────────────────────────────────────────

    def _switch_tab(self, index: int, active_btn: QPushButton):
        self._stack.setCurrentIndex(index)
        for btn in self._nav_btns:
            btn.setProperty("active", btn is active_btn)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
