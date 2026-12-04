"""Report Generator Tab — WiFi Security Audit Dashboard"""

import os
import subprocess
import platform
from datetime import datetime

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QPlainTextEdit, QFileDialog, QMessageBox,
    QComboBox, QProgressBar,
)
from PyQt5.QtCore import Qt, QTimer

from core.network_scanner import scan_networks
from core.security_checker import run_full_audit
from core.report_generator import (
    generate_text_report, generate_html_report,
    save_text_report, save_html_report,
    get_default_save_dir, get_timestamped_filename,
)
from ui.themes import PRIMARY_BTN, SUCCESS_BTN, DANGER_BTN, TERMINAL_STYLE


class ReportTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._networks = []
        self._audit_result = None
        self._last_saved_path = None
        self._init_ui()

    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # ── Header ──────────────────────────────────────────────────────────
        hdr = QHBoxLayout()
        title = QLabel("Report Generator")
        title.setStyleSheet("font-size:20px;font-weight:bold;color:#00D4FF;")
        hdr.addWidget(title)
        hdr.addStretch()
        root.addLayout(hdr)

        # ── Control bar ─────────────────────────────────────────────────────
        ctrl = QFrame()
        ctrl.setStyleSheet("""
            QFrame{background:#0D1626;border:1px solid #1A3A5C;border-radius:10px;}
        """)
        ctrl_lay = QHBoxLayout(ctrl)
        ctrl_lay.setContentsMargins(16, 14, 16, 14)
        ctrl_lay.setSpacing(12)

        # Format selector
        ctrl_lay.addWidget(QLabel("Format:"))
        self._fmt = QComboBox()
        self._fmt.addItems(["Plain Text (.txt)", "HTML Report (.html)"])
        self._fmt.setFixedWidth(180)
        self._fmt.currentIndexChanged.connect(self._on_format_change)
        ctrl_lay.addWidget(self._fmt)

        ctrl_lay.addStretch()

        # Buttons
        self._gen_btn = QPushButton("  ⚡  Generate Report")
        self._gen_btn.setStyleSheet(PRIMARY_BTN)
        self._gen_btn.clicked.connect(self._generate)
        ctrl_lay.addWidget(self._gen_btn)

        self._save_btn = QPushButton("  💾  Save Report")
        self._save_btn.setStyleSheet(SUCCESS_BTN)
        self._save_btn.setEnabled(False)
        self._save_btn.clicked.connect(self._save)
        ctrl_lay.addWidget(self._save_btn)

        self._open_btn = QPushButton("  ↗  Open File")
        self._open_btn.setEnabled(False)
        self._open_btn.clicked.connect(self._open_file)
        ctrl_lay.addWidget(self._open_btn)

        root.addWidget(ctrl)

        # ── Progress / status ────────────────────────────────────────────────
        self._status = QLabel("Click 'Generate Report' to scan and produce a full audit report.")
        self._status.setStyleSheet("color:#7BA5CC;font-size:11px;")
        root.addWidget(self._status)

        self._progress = QProgressBar()
        self._progress.setRange(0, 0)   # indeterminate
        self._progress.setFixedHeight(4)
        self._progress.setVisible(False)
        self._progress.setStyleSheet("""
            QProgressBar{background:#060B14;border:none;border-radius:2px;}
            QProgressBar::chunk{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #00D4FF,stop:1 #A855F7);border-radius:2px;}
        """)
        root.addWidget(self._progress)

        # ── Preview area ─────────────────────────────────────────────────────
        preview_lbl = QLabel("Report Preview")
        preview_lbl.setStyleSheet(
            "color:#7BA5CC;font-size:11px;font-weight:bold;letter-spacing:1px;")
        root.addWidget(preview_lbl)

        self._preview = QPlainTextEdit()
        self._preview.setReadOnly(True)
        self._preview.setObjectName("Terminal")
        self._preview.setStyleSheet(TERMINAL_STYLE + """
            QPlainTextEdit#Terminal{font-size:10px;}
        """)
        self._preview.setPlaceholderText(
            "Report content will appear here after generation…")
        root.addWidget(self._preview, 1)

        # ── Info strip ────────────────────────────────────────────────────────
        info = QFrame()
        info.setStyleSheet("""
            QFrame{background:rgba(0,212,255,0.06);
                   border:1px solid rgba(0,212,255,0.2);border-radius:8px;}
        """)
        info_lay = QHBoxLayout(info)
        info_lay.setContentsMargins(16, 10, 16, 10)
        info_lbl = QLabel(
            "ℹ  Reports are generated from passive network scans only. "
            "No offensive tools are used. Suitable for authorized security audits and school projects.")
        info_lbl.setStyleSheet(
            "color:#00D4FF;font-size:10px;background:transparent;")
        info_lbl.setWordWrap(True)
        info_lay.addWidget(info_lbl)
        root.addWidget(info)

    # ── slots ─────────────────────────────────────────────────────────────────

    def _on_format_change(self):
        self._save_btn.setEnabled(False)
        self._open_btn.setEnabled(False)
        self._preview.clear()
        self._last_saved_path = None

    def _generate(self):
        self._gen_btn.setEnabled(False)
        self._save_btn.setEnabled(False)
        self._open_btn.setEnabled(False)
        self._progress.setVisible(True)
        self._status.setText("Scanning networks…")
        self._preview.clear()

        # Use QTimer to let UI update before blocking calls
        QTimer.singleShot(100, self._do_generate)

    def _do_generate(self):
        try:
            self._networks = scan_networks()
            self._status.setText(
                f"Found {len(self._networks)} networks. Running security audit…")

            self._audit_result = run_full_audit(self._networks)

            fmt_index = self._fmt.currentIndex()
            if fmt_index == 0:
                content = generate_text_report(self._audit_result, self._networks)
                self._preview.setPlainText(content)
            else:
                content = generate_html_report(self._audit_result, self._networks)
                # Show a readable summary in preview (not raw HTML)
                lines = [
                    f"HTML report generated — {len(content)} characters.",
                    f"Networks: {len(self._networks)}  |  "
                    f"Findings: {len(self._audit_result['findings'])}  |  "
                    f"Score: {self._audit_result['security_score']}/100",
                    "",
                    "Save to .html and open in a browser for the full styled report.",
                    "",
                    "── Findings Summary ────────────────────────────────────────",
                ]
                for f in self._audit_result["findings"]:
                    lines.append(f"[{f['risk']}] {f['title']}")
                    lines.append(f"     ↳ {f['recommendation']}")
                self._preview.setPlainText("\n".join(lines))

            score = self._audit_result["security_score"]
            rating = self._audit_result["overall_rating"]
            n_findings = len(self._audit_result["findings"])
            self._status.setText(
                f"✓ Report ready — Score: {score}/100 ({rating}) | "
                f"{n_findings} findings | {len(self._networks)} networks scanned.")

            self._save_btn.setEnabled(True)

        except Exception as exc:
            self._status.setText(f"Error: {exc}")
            self._preview.setPlainText(f"Error generating report:\n{exc}")

        finally:
            self._progress.setVisible(False)
            self._gen_btn.setEnabled(True)

    def _save(self):
        fmt_index = self._fmt.currentIndex()
        ext = "txt" if fmt_index == 0 else "html"
        default_name = get_timestamped_filename(ext)
        default_dir = get_default_save_dir()
        default_path = os.path.join(default_dir, default_name)

        filter_str = ("Text Files (*.txt)" if ext == "txt"
                      else "HTML Files (*.html)")
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Audit Report", default_path, filter_str)

        if not path:
            return

        try:
            if ext == "txt":
                save_text_report(self._audit_result, self._networks, path)
            else:
                save_html_report(self._audit_result, self._networks, path)

            self._last_saved_path = path
            self._open_btn.setEnabled(True)
            self._status.setText(f"✓ Saved to: {path}")
            QMessageBox.information(self, "Saved",
                                    f"Report saved successfully:\n{path}")
        except Exception as exc:
            QMessageBox.warning(self, "Save Error", str(exc))

    def _open_file(self):
        if not self._last_saved_path or not os.path.exists(self._last_saved_path):
            return
        try:
            if platform.system() == "Windows":
                os.startfile(self._last_saved_path)
            elif platform.system() == "Darwin":
                subprocess.call(["open", self._last_saved_path])
            else:
                subprocess.call(["xdg-open", self._last_saved_path])
        except Exception as exc:
            QMessageBox.warning(self, "Error", str(exc))

    # ── public API ────────────────────────────────────────────────────────────

    def pre_populate(self, audit_result, networks):
        """Called from main window when audit data is already available."""
        self._audit_result = audit_result
        self._networks = networks
        if audit_result and networks:
            self._save_btn.setEnabled(True)
            self._status.setText(
                f"Data ready from Security Check tab — click Generate or Save.")
