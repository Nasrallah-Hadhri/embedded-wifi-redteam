from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QCheckBox, QPushButton, QFrame, QMessageBox
from ui.themes import CARD_STYLE, PRIMARY_BTN

class ConfigAttacksTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Router Configuration Checklist")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00D4FF;")
        layout.addWidget(title)

        card = QFrame()
        card.setStyleSheet(CARD_STYLE)
        clayout = QVBoxLayout(card)
        
        clayout.addWidget(QLabel("Audit your home router configuration against these common misconfigurations:"))
        
        self.c1 = QCheckBox("Default Admin Credentials Changed (e.g., not admin/admin)")
        self.c2 = QCheckBox("WPS (WiFi Protected Setup) Disabled")
        self.c3 = QCheckBox("Firmware Updated Recently")
        self.c4 = QCheckBox("WPA2-AES or WPA3 Enabled (No WEP or TKIP)")
        self.c5 = QCheckBox("Remote Management (WAN Admin Access) Disabled")
        self.c6 = QCheckBox("Guest Network Isolated (if applicable)")
        
        clayout.addWidget(self.c1)
        clayout.addWidget(self.c2)
        clayout.addWidget(self.c3)
        clayout.addWidget(self.c4)
        clayout.addWidget(self.c5)
        clayout.addWidget(self.c6)
        
        btn = QPushButton("Calculate Config Score")
        btn.setStyleSheet(PRIMARY_BTN)
        btn.clicked.connect(self.score)
        clayout.addWidget(btn)
        
        layout.addWidget(card)
        layout.addStretch()
        self.setLayout(layout)

    def score(self):
        checks = [self.c1, self.c2, self.c3, self.c4, self.c5, self.c6]
        score = sum(1 for c in checks if c.isChecked())
        total = len(checks)
        
        msg = QMessageBox()
        msg.setWindowTitle("Router Security Score")
        if score == total:
            msg.setText("Excellent! Your router is well-configured.")
        elif score > total / 2:
            msg.setText(f"Score: {score}/{total}. Good, but some improvements are needed.")
        else:
            msg.setText(f"Score: {score}/{total}. Warning: Your router is highly vulnerable.")
        msg.exec_()
