from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from ui.themes import CARD_STYLE

class SocialEngTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Credential Theft via Social Engineering")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00D4FF;")
        layout.addWidget(title)

        desc = QLabel("Sometimes the easiest way to get a WiFi password isn't hacking the encryption, but tricking the user.")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        card = QFrame()
        card.setStyleSheet(CARD_STYLE)
        clayout = QVBoxLayout(card)
        
        clayout.addWidget(QLabel("Common Attack: Captive Portal Phishing"))
        phish = QLabel("1. Attacker sets up a rogue AP and deauths the victim.\n2. Victim connects to the rogue AP.\n3. A fake login page pops up (Captive Portal) saying 'Firmware Upgrade in Progress: Please enter WiFi password to continue'.\n4. Victim enters the password, attacker captures it.")
        phish.setWordWrap(True)
        clayout.addWidget(phish)
        layout.addWidget(card)
        
        def_card = QFrame()
        def_card.setStyleSheet(CARD_STYLE)
        dlayout = QVBoxLayout(def_card)
        dtitle = QLabel("Defense strategies")
        dtitle.setStyleSheet("color: #00FF9C;")
        dlayout.addWidget(dtitle)
        dtext = QLabel("• Never type your home WiFi password into a web browser page.\n• Routers do not ask for the WiFi password to perform updates.\n• Be suspicious of unexpected pop-up login pages on known networks.")
        dtext.setWordWrap(True)
        dlayout.addWidget(dtext)
        layout.addWidget(def_card)

        layout.addStretch()
        self.setLayout(layout)
