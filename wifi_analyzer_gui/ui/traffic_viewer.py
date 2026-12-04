"""Traffic Viewer Tab — WiFi Security Audit Dashboard"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QSplitter,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont

from core.traffic_analyzer import get_active_connections, get_traffic_summary, get_arp_table
from ui.themes import PRIMARY_BTN


class _StatCard(QFrame):
    def __init__(self, value, label, color, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{ background:#0D1626; border:1px solid #1A3A5C;
                      border-top:3px solid {color}; border-radius:8px; }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(3)
        self._v = QLabel(value)
        self._v.setAlignment(Qt.AlignCenter)
        self._v.setStyleSheet(f"font-size:28px;font-weight:bold;color:{color};background:transparent;")
        lb = QLabel(label)
        lb.setAlignment(Qt.AlignCenter)
        lb.setStyleSheet("font-size:9px;color:#3D6080;letter-spacing:1px;background:transparent;")
        lay.addWidget(self._v)
        lay.addWidget(lb)

    def set_value(self, v):
        self._v.setText(v)


class TrafficViewerTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._connections = []
        self._arp_entries = []
        self._init_ui()
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(700, self._refresh)

    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Traffic Analysis")
        title.setStyleSheet("font-size:20px;font-weight:bold;color:#00D4FF;")
        hdr.addWidget(title)
        hdr.addStretch()
        self._ts = QLabel("")
        self._ts.setStyleSheet("color:#3D6080;font-size:10px;")
        hdr.addWidget(self._ts)
        self._btn = QPushButton("  ↻  Refresh")
        self._btn.setStyleSheet(PRIMARY_BTN)
        self._btn.clicked.connect(self._refresh)
        hdr.addWidget(self._btn)
        root.addLayout(hdr)

        # Stat cards
        row = QHBoxLayout()
        self._c_total   = _StatCard("--", "ACTIVE PORTS",    "#00D4FF")
        self._c_secure  = _StatCard("--", "SECURE",          "#00FF9C")
        self._c_insecure= _StatCard("--", "INSECURE",        "#FF3C5A")
        self._c_pct     = _StatCard("--", "SECURE %",        "#A855F7")
        for c in [self._c_total, self._c_secure, self._c_insecure, self._c_pct]:
            row.addWidget(c)
        root.addLayout(row)

        # Splitter: connections | arp
        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("QSplitter::handle{background:#1A3A5C;width:2px;}")

        left = QWidget(); left.setStyleSheet("background:transparent;")
        ll = QVBoxLayout(left); ll.setContentsMargins(0,0,8,0); ll.setSpacing(6)
        ll.addWidget(self._section_label("Active Connections / Listening Ports"))
        self._conn_tbl = self._make_table(["Port","Proto","Service","Status","Description"])
        self._conn_tbl.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        for col, w in zip(range(4), [60, 50, 80, 85]):
            self._conn_tbl.setColumnWidth(col, w)
        ll.addWidget(self._conn_tbl)
        splitter.addWidget(left)

        right = QWidget(); right.setStyleSheet("background:transparent;")
        rl = QVBoxLayout(right); rl.setContentsMargins(8,0,0,0); rl.setSpacing(6)
        rl.addWidget(self._section_label("Network Neighbours (ARP)"))
        self._arp_tbl = self._make_table(["IP Address","MAC Address","Type"])
        self._arp_tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        rl.addWidget(self._arp_tbl)
        splitter.addWidget(right)

        splitter.setSizes([600, 380])
        root.addWidget(splitter, 1)

        # Alert bar
        self._alert = QFrame()
        self._alert.setStyleSheet("""
            QFrame{background:rgba(255,60,90,0.08);
                   border:1px solid #FF3C5A;border-radius:8px;}
        """)
        self._alert.setVisible(False)
        al = QHBoxLayout(self._alert); al.setContentsMargins(14,8,14,8)
        self._alert_lbl = QLabel("")
        self._alert_lbl.setStyleSheet("color:#FF3C5A;font-size:11px;background:transparent;")
        self._alert_lbl.setWordWrap(True)
        al.addWidget(QLabel("⚠  "))
        al.addWidget(self._alert_lbl, 1)
        root.addWidget(self._alert)

    def _section_label(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color:#7BA5CC;font-size:11px;font-weight:bold;letter-spacing:1px;")
        return lbl

    def _make_table(self, headers):
        t = QTableWidget(0, len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.setEditTriggers(QTableWidget.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectRows)
        t.setAlternatingRowColors(True)
        t.verticalHeader().setVisible(False)
        t.setStyleSheet("""
            QTableWidget{background:#060B14;alternate-background-color:#0D1626;
                         border:1px solid #1A3A5C;gridline-color:#0F2037;border-radius:6px;}
            QTableWidget::item{padding:5px 8px;}
            QTableWidget::item:selected{background:rgba(0,212,255,0.15);color:#00D4FF;}
            QHeaderView::section{background:#0F2037;color:#00D4FF;border:none;
                border-bottom:1px solid #1A3A5C;padding:6px 8px;
                font-size:10px;font-weight:bold;letter-spacing:1px;}
        """)
        return t

    def _item(self, text, color="#E2F0FF"):
        it = QTableWidgetItem(text)
        it.setForeground(QColor(color))
        return it

    def _refresh(self):
        self._btn.setEnabled(False)
        self._connections = get_active_connections()
        self._arp_entries = get_arp_table()
        s = get_traffic_summary(self._connections)

        self._c_total.set_value(str(s["total"]))
        self._c_secure.set_value(str(s["secure"]))
        self._c_insecure.set_value(str(s["insecure"]))
        self._c_pct.set_value(f"{s['https_percentage']}%")
        self._ts.setText(f"Last refresh: {s['timestamp']}")

        STATUS_COLORS = {"SECURE":"#00FF9C","INSECURE":"#FF3C5A",
                         "CAUTION":"#FF8C00","INFO":"#00D4FF"}

        self._conn_tbl.setRowCount(0)
        for row, c in enumerate(self._connections):
            self._conn_tbl.insertRow(row)
            sc = STATUS_COLORS.get(c.get("status","INFO"), "#7BA5CC")
            self._conn_tbl.setItem(row, 0, self._item(c["port"]))
            self._conn_tbl.setItem(row, 1, self._item(c["transport"], "#7BA5CC"))
            self._conn_tbl.setItem(row, 2, self._item(c["protocol"], c.get("color","#7BA5CC")))
            si = self._item(c.get("status","?"), sc)
            f = QFont(); f.setBold(True); si.setFont(f)
            self._conn_tbl.setItem(row, 3, si)
            self._conn_tbl.setItem(row, 4, self._item(c["description"], "#7BA5CC"))

        self._arp_tbl.setRowCount(0)
        for row, e in enumerate(self._arp_entries):
            self._arp_tbl.insertRow(row)
            self._arp_tbl.setItem(row, 0, self._item(e["ip"], "#00D4FF"))
            self._arp_tbl.setItem(row, 1, self._item(e["mac"], "#7BA5CC"))
            self._arp_tbl.setItem(row, 2, self._item(e["type"], "#A855F7"))

        risky = s.get("risk_services", [])
        if risky:
            names = ", ".join(r["protocol"] for r in risky[:5])
            self._alert_lbl.setText(
                f"Insecure plaintext services detected: {names}. "
                "These transmit data without encryption — avoid on shared/public networks.")
            self._alert.setVisible(True)
        else:
            self._alert.setVisible(False)

        self._btn.setEnabled(True)
