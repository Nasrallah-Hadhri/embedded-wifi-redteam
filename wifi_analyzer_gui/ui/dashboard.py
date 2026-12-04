from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTableWidget, QTableWidgetItem, QHeaderView, 
                             QPushButton, QFrame, QProgressBar)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon

from core.network_scanner import scan_networks, get_risk_score, get_risk_color
from ui.themes import CARD_STYLE, PRIMARY_BTN

class DashboardTab(QWidget):
    def __init__(self):
        super().__init__()
        self.networks = []
        self.init_ui()
        
        # Setup auto-refresh timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.scan)
        self.refresh_timer.start(10000) # Scan every 10s
        
        # Initial scan
        QTimer.singleShot(500, self.scan)

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # --- Top row: Status Cards ---
        top_layout = QHBoxLayout()
        
        # Card 1: Score
        self.score_card = QFrame()
        self.score_card.setStyleSheet(CARD_STYLE)
        score_layout = QVBoxLayout(self.score_card)
        score_layout.addWidget(QLabel("ENVIRONMENT SECURITY SCORE"))
        self.score_lbl = QLabel("--")
        self.score_lbl.setStyleSheet("font-size: 36px; font-weight: bold; color: #00FF9C;")
        score_layout.addWidget(self.score_lbl)
        top_layout.addWidget(self.score_card)
        
        # Card 2: Networks Found
        self.nets_card = QFrame()
        self.nets_card.setStyleSheet(CARD_STYLE)
        nets_layout = QVBoxLayout(self.nets_card)
        nets_layout.addWidget(QLabel("NETWORKS DETECTED"))
        self.nets_lbl = QLabel("--")
        self.nets_lbl.setStyleSheet("font-size: 36px; font-weight: bold; color: #00D4FF;")
        nets_layout.addWidget(self.nets_lbl)
        top_layout.addWidget(self.nets_card)
        
        layout.addLayout(top_layout)
        
        # --- Controls ---
        ctrl_layout = QHBoxLayout()
        self.scan_btn = QPushButton("Scan Environment")
        self.scan_btn.setStyleSheet(PRIMARY_BTN)
        self.scan_btn.clicked.connect(self.scan)
        ctrl_layout.addWidget(self.scan_btn)
        
        self.status_lbl = QLabel("Ready.")
        self.status_lbl.setStyleSheet("color: #7BA5CC;")
        ctrl_layout.addWidget(self.status_lbl)
        ctrl_layout.addStretch()
        
        layout.addLayout(ctrl_layout)
        
        # --- Table ---
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["SSID", "BSSID", "Signal", "Security", "WPS", "Risk"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        
        layout.addWidget(self.table)
        self.setLayout(layout)

    def scan(self):
        self.status_lbl.setText("Scanning... (Passive Mode)")
        self.scan_btn.setEnabled(False)
        self.table.setRowCount(0)
        
        # Call scanner (synchronously for simplicity in UI, usually should be thread)
        self.networks = scan_networks()
        
        self.update_ui()
        self.status_lbl.setText(f"Scan complete. Found {len(self.networks)} networks.")
        self.scan_btn.setEnabled(True)

    def update_ui(self):
        self.nets_lbl.setText(str(len(self.networks)))
        
        score = get_risk_score(self.networks)
        self.score_lbl.setText(f"{score}/100")
        if score > 80:
            self.score_lbl.setStyleSheet("font-size: 36px; font-weight: bold; color: #00FF9C;")
        elif score > 50:
            self.score_lbl.setStyleSheet("font-size: 36px; font-weight: bold; color: #FF8C00;")
        else:
            self.score_lbl.setStyleSheet("font-size: 36px; font-weight: bold; color: #FF3C5A;")
            
        self.table.setRowCount(len(self.networks))
        
        for row, net in enumerate(self.networks):
            self.table.setItem(row, 0, QTableWidgetItem(net["ssid"]))
            self.table.setItem(row, 1, QTableWidgetItem(net["bssid"]))
            
            sig_item = QTableWidgetItem(f"{net['signal']}%")
            self.table.setItem(row, 2, sig_item)
            
            self.table.setItem(row, 3, QTableWidgetItem(net["security"]))
            
            wps_text = "Yes" if net.get("wps") else "No"
            wps_item = QTableWidgetItem(wps_text)
            if net.get("wps"):
                wps_item.setForeground(Qt.red)
            self.table.setItem(row, 4, wps_item)
            
            risk = net["risk"]
            risk_item = QTableWidgetItem(risk.upper())
            color = get_risk_color(risk)
            risk_item.setStyleSheet(f"color: {color}; font-weight: bold;")
            # PyQt5 doesn't easily set item stylesheet, use foreground color
            if risk == "low": risk_item.setForeground(Qt.green)
            elif risk == "medium": risk_item.setForeground(Qt.yellow)
            else: risk_item.setForeground(Qt.red)
            
            self.table.setItem(row, 5, risk_item)
