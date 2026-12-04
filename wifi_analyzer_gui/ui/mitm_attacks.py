from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from ui.themes import CARD_STYLE

class MITMAttacksTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Man-in-the-Middle & Rogue AP (Evil Twin)")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00D4FF;")
        layout.addWidget(title)

        desc = QLabel("An Evil Twin is a rogue WiFi access point that appears to be legitimate but is set up to eavesdrop on wireless communications.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #7BA5CC;")
        layout.addWidget(desc)

        card = QFrame()
        card.setStyleSheet(CARD_STYLE)
        card_layout = QVBoxLayout(card)
        
        concept = QLabel("How it works:\n\n1. Attacker creates an open hotspot with the same SSID as a public network (e.g., 'Starbucks WiFi').\n2. Attacker sends deauth packets to legitimate AP to force users to disconnect.\n3. Victim's device automatically connects to the attacker's stronger fake AP.\n4. Attacker routes traffic to internet but intercepts all unencrypted data and DNS requests.")
        concept.setWordWrap(True)
        card_layout.addWidget(concept)
        
        layout.addWidget(card)
        
        def_card = QFrame()
        def_card.setStyleSheet(CARD_STYLE)
        def_layout = QVBoxLayout(def_card)
        def_title = QLabel("Defense Strategies")
        def_title.setStyleSheet("color: #00FF9C; font-weight: bold;")
        def_layout.addWidget(def_title)
        
        def_text = QLabel("• Disable 'Auto-Join' for open networks.\n• Use a VPN on public WiFi to encrypt all traffic.\n• Verify SSL/TLS certificates (HTTPS) in your browser.\n• Prefer networks with 802.1x or WPA3 protections.")
        def_layout.addWidget(def_text)
        layout.addWidget(def_card)
        
        layout.addStretch()
        self.setLayout(layout)
