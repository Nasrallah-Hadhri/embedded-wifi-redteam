from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame, QPushButton, QPlainTextEdit, QHBoxLayout
from ui.themes import CARD_STYLE, DANGER_BTN, TERMINAL_STYLE
from core.attack_simulator import SimulationThread

class DisruptionTab(QWidget):
    def __init__(self):
        super().__init__()
        self.sim_thread = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Network Disruption (Deauthentication)")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00D4FF;")
        layout.addWidget(title)

        desc = QLabel("Deauth attacks send forged management frames to force a client off a network. This is often step 1 to capture a handshake or force connection to an Evil Twin.")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        ctrl_layout = QHBoxLayout()
        self.deauth_btn = QPushButton("Simulate Deauth Attack")
        self.deauth_btn.setStyleSheet(DANGER_BTN)
        self.deauth_btn.clicked.connect(self.start_sim)
        ctrl_layout.addWidget(self.deauth_btn)
        ctrl_layout.addStretch()
        layout.addLayout(ctrl_layout)

        self.terminal = QPlainTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setStyleSheet(TERMINAL_STYLE)
        layout.addWidget(self.terminal)

        def_card = QFrame()
        def_card.setStyleSheet(CARD_STYLE)
        def_layout = QVBoxLayout(def_card)
        def_title = QLabel("Defense: PMF (802.11w)")
        def_title.setStyleSheet("color: #00FF9C; font-weight: bold;")
        def_layout.addWidget(def_title)
        
        def_text = QLabel("Protected Management Frames (PMF) encrypt management frames, making deauth spoofing impossible. PMF is mandatory in WPA3 and optional in WPA2.")
        def_text.setWordWrap(True)
        def_layout.addWidget(def_text)
        layout.addWidget(def_card)

        self.setLayout(layout)

    def start_sim(self):
        if self.sim_thread and self.sim_thread.isRunning():
            return
        self.terminal.clear()
        self.sim_thread = SimulationThread("deauth", "Target_Client_MAC")
        self.sim_thread.update_signal.connect(self.terminal.appendPlainText)
        self.sim_thread.start()
