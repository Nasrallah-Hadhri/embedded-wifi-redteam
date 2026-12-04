"""
Security Check Tab — WiFi Security Audit Dashboard
===================================================
Runs full security audit against scanned networks.
Displays colour-coded findings with risk levels and recommendations.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QScrollArea, QSizePolicy, QProgressBar,
    QSpacerItem,
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor

from core.network_scanner import scan_networks
from core.security_checker import run_full_audit, get_finding_color
from ui.themes import PRIMARY_BTN, CARD_STYLE, SUCCESS_BTN


# ── Risk badge colours ────────────────────────────────────────────────────────
RISK_BG = {
    "CRITICAL": "rgba(255,0,51,0.15)",
    "HIGH":     "rgba(255,60,90,0.12)",
    "MEDIUM":   "rgba(255,140,0,0.12)",
    "LOW":      "rgba(255,215,0,0.10)",
    "INFO":     "rgba(0,212,255,0.10)",
}
RISK_BORDER = {
    "CRITICAL": "#FF0033",
    "HIGH":     "#FF3C5A",
    "MEDIUM":   "#FF8C00",
    "LOW":      "#FFD700",
    "INFO":     "#00D4FF",
}
RISK_LABEL_COLOR = {
    "CRITICAL": "#FF0033",
    "HIGH":     "#FF3C5A",
    "MEDIUM":   "#FF8C00",
    "LOW":      "#FFD700",
    "INFO":     "#00D4FF",
}


class FindingCard(QFrame):
    """A single finding card with badge, title, detail, and recommendation."""

    def __init__(self, finding: dict, parent=None):
        super().__init__(parent)
        risk = finding["risk"]
        bg = RISK_BG.get(risk, "rgba(27,56,92,0.3)")
        border = RISK_BORDER.get(risk, "#1A3A5C")
        label_color = RISK_LABEL_COLOR.get(risk, "#7BA5CC")

        self.setStyleSheet(f"""
            QFrame {{
                background: {bg};
                border: 1px solid {border};
                border-left: 4px solid {border};
                border-radius: 8px;
                padding: 2px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        # Top row: badge + title
        top_row = QHBoxLayout()
        badge = QLabel(f" {risk} ")
        badge.setStyleSheet(f"""
            background: {border}33;
            color: {label_color};
            font-size: 9px;
            font-weight: bold;
            border: 1px solid {border};
            border-radius: 3px;
            padding: 1px 6px;
        """)
        badge.setFixedHeight(18)
        badge.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)

        title = QLabel(finding["title"])
        title.setStyleSheet("font-size: 12px; font-weight: bold; color: #E2F0FF;")

        top_row.addWidget(badge)
        top_row.addSpacerItem(QSpacerItem(8, 0, QSizePolicy.Fixed))
        top_row.addWidget(title, 1)
        layout.addLayout(top_row)

        if finding.get("affected"):
            affected = QLabel(f"Affected: {finding['affected']}")
            affected.setStyleSheet("color: #7BA5CC; font-size: 10px;")
            layout.addWidget(affected)

        detail = QLabel(finding["detail"])
        detail.setWordWrap(True)
        detail.setStyleSheet("color: #7BA5CC; font-size: 11px;")
        layout.addWidget(detail)

        rec = QLabel(f"✓  {finding['recommendation']}")
        rec.setWordWrap(True)
        rec.setStyleSheet("color: #00FF9C; font-size: 11px;")
        layout.addWidget(rec)


class SummaryBar(QFrame):
    """Top summary row showing score + finding counts."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                background: #0D1626;
                border: 1px solid #1A3A5C;
                border-radius: 10px;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(0)

        self._score_lbl = self._make_stat("--", "SECURITY SCORE", "#00FF9C")
        self._rating_lbl = self._make_stat("--", "RATING", "#00D4FF")
        self._crit_lbl  = self._make_stat("0", "CRITICAL", "#FF0033")
        self._high_lbl  = self._make_stat("0", "HIGH", "#FF3C5A")
        self._med_lbl   = self._make_stat("0", "MEDIUM", "#FF8C00")
        self._low_lbl   = self._make_stat("0", "LOW", "#FFD700")

        for widget in [self._score_lbl, self._rating_lbl, self._crit_lbl,
                       self._high_lbl, self._med_lbl, self._low_lbl]:
            layout.addWidget(widget, 1)

    def _make_stat(self, value: str, label: str, color: str) -> QFrame:
        f = QFrame()
        f.setStyleSheet("QFrame { background: transparent; border: none; }")
        v = QVBoxLayout(f)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(2)

        val_lbl = QLabel(value)
        val_lbl.setAlignment(Qt.AlignCenter)
        val_lbl.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {color};")
        val_lbl.setObjectName(f"val_{label}")

        lbl = QLabel(label)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("font-size: 9px; color: #3D6080; letter-spacing: 1px;")

        v.addWidget(val_lbl)
        v.addWidget(lbl)

        # Store ref
        f._value_label = val_lbl
        f._color = color
        return f

    def update_stats(self, result: dict):
        score = result["security_score"]
        color = result["rating_color"]
        self._score_lbl._value_label.setText(str(score))
        self._score_lbl._value_label.setStyleSheet(
            f"font-size: 28px; font-weight: bold; color: {color};")

        self._rating_lbl._value_label.setText(result["overall_rating"])
        self._rating_lbl._value_label.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {color};")

        counts = result["counts"]
        self._crit_lbl._value_label.setText(str(counts.get("CRITICAL", 0)))
        self._high_lbl._value_label.setText(str(counts.get("HIGH", 0)))
        self._med_lbl._value_label.setText(str(counts.get("MEDIUM", 0)))
        self._low_lbl._value_label.setText(str(counts.get("LOW", 0)))


class SecurityCheckTab(QWidget):
    """Full security audit panel."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._networks = []
        self._audit_result = None
        self._init_ui()
        # Auto-run after slight delay
        QTimer.singleShot(800, self._run_audit)

    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Security Audit")
        title.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #00D4FF;")
        hdr.addWidget(title)
        hdr.addStretch()

        self._status_lbl = QLabel("Ready — click Run Audit to start.")
        self._status_lbl.setStyleSheet("color: #7BA5CC; font-size: 11px;")
        hdr.addWidget(self._status_lbl)

        self._run_btn = QPushButton("  ▶  Run Full Audit")
        self._run_btn.setStyleSheet(PRIMARY_BTN)
        self._run_btn.clicked.connect(self._run_audit)
        hdr.addWidget(self._run_btn)
        root.addLayout(hdr)

        # Summary bar
        self._summary = SummaryBar()
        root.addWidget(self._summary)

        # Scroll area for findings
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical { background: #060B14; width: 8px; }
            QScrollBar::handle:vertical { background: #1A3A5C; border-radius: 4px; }
            QScrollBar::handle:vertical:hover { background: #00D4FF; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self._findings_widget = QWidget()
        self._findings_widget.setStyleSheet("background: transparent;")
        self._findings_layout = QVBoxLayout(self._findings_widget)
        self._findings_layout.setContentsMargins(0, 0, 8, 0)
        self._findings_layout.setSpacing(8)
        self._findings_layout.addStretch()

        scroll.setWidget(self._findings_widget)
        root.addWidget(scroll, 1)

    def _run_audit(self):
        self._run_btn.setEnabled(False)
        self._status_lbl.setText("Scanning networks…")

        # Scan networks
        self._networks = scan_networks()
        self._audit_result = run_full_audit(self._networks)

        self._status_lbl.setText(
            f"Audit complete — {len(self._audit_result['findings'])} findings "
            f"across {len(self._networks)} networks."
        )
        self._summary.update_stats(self._audit_result)
        self._populate_findings(self._audit_result["findings"])
        self._run_btn.setEnabled(True)

    def _populate_findings(self, findings: list):
        # Clear old cards
        while self._findings_layout.count() > 1:
            item = self._findings_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not findings:
            ok = QLabel("✓  No security issues detected. Environment looks clean.")
            ok.setStyleSheet(
                "color: #00FF9C; font-size: 13px; padding: 20px;")
            ok.setAlignment(Qt.AlignCenter)
            self._findings_layout.insertWidget(0, ok)
            return

        for f in findings:
            card = FindingCard(f)
            self._findings_layout.insertWidget(
                self._findings_layout.count() - 1, card)

    def get_audit_result(self):
        return self._audit_result

    def get_networks(self):
        return self._networks
