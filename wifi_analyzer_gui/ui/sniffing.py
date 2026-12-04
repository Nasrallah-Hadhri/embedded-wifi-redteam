from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from ui.themes import CARD_STYLE

class SniffingTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Traffic Sniffing & Monitoring")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00D4FF;")
        layout.addWidget(title)

        desc = QLabel("On open networks (or if an attacker cracks WPA2), they can passively observe all network traffic using tools like Wireshark.")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        card1 = QFrame()
        card1.setStyleSheet(CARD_STYLE)
        l1 = QVBoxLayout(card1)
        l1.addWidget(QLabel("Unencrypted Traffic (HTTP, FTP, Telnet)"))
        text1 = QLabel("Data is sent in plain text. An attacker can see passwords, session cookies, and the exact content of web pages visited.")
        text1.setWordWrap(True)
        text1.setStyleSheet("color: #FF3C5A;")
        l1.addWidget(text1)
        layout.addWidget(card1)

        card2 = QFrame()
        card2.setStyleSheet(CARD_STYLE)
        l2 = QVBoxLayout(card2)
        l2.addWidget(QLabel("Encrypted Traffic (HTTPS, SSH, VPN)"))
        text2 = QLabel("Data is mathematically scrambled. The attacker can only see metadata (source IP, destination IP, volume of data, timing), but NOT the content or passwords.")
        text2.setWordWrap(True)
        text2.setStyleSheet("color: #00FF9C;")
        l2.addWidget(text2)
        layout.addWidget(card2)

        layout.addStretch()
        self.setLayout(layout)
