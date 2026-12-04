from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QGroupBox, QLineEdit, QPushButton, QProgressBar, 
                             QPlainTextEdit, QComboBox)
from PyQt5.QtCore import Qt
from core.password_analyzer import evaluate_password
from core.attack_simulator import SimulationThread
from ui.themes import TERMINAL_STYLE, PRIMARY_BTN, DANGER_BTN

class AuthAttacksTab(QWidget):
    def __init__(self):
        super().__init__()
        self.sim_thread = None
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        title = QLabel("Authentication Attacks (Simulations)")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00D4FF;")
        main_layout.addWidget(title)

        desc = QLabel("These attacks target weak passwords and vulnerabilities like WPS. "
                      "A strong WPA2/WPA3 password is the primary defense.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #7BA5CC;")
        main_layout.addWidget(desc)

        # --- Password Strength Analyzer ---
        pwd_group = QGroupBox("Password Strength Analyzer (Defense)")
        pwd_layout = QVBoxLayout()
        
        input_layout = QHBoxLayout()
        self.pwd_input = QLineEdit()
        self.pwd_input.setPlaceholderText("Enter a password to test...")
        self.pwd_input.textChanged.connect(self.check_password)
        input_layout.addWidget(self.pwd_input)
        pwd_layout.addLayout(input_layout)
        
        self.pwd_bar = QProgressBar()
        self.pwd_bar.setMaximum(6)
        self.pwd_bar.setValue(0)
        pwd_layout.addWidget(self.pwd_bar)
        
        self.pwd_feedback = QLabel("Enter a password above.")
        pwd_layout.addWidget(self.pwd_feedback)
        
        pwd_group.setLayout(pwd_layout)
        main_layout.addWidget(pwd_group)

        # --- Attack Simulators ---
        sim_layout = QHBoxLayout()
        
        # Brute Force
        bf_group = QGroupBox("Brute Force Simulation")
        bf_layout = QVBoxLayout()
        self.target_combo = QComboBox()
        self.target_combo.addItems(["Target_AP_1", "Guest_Wifi", "Home_Network"])
        bf_layout.addWidget(QLabel("Target AP:"))
        bf_layout.addWidget(self.target_combo)
        
        self.bf_btn = QPushButton("Simulate Brute Force")
        self.bf_btn.setStyleSheet(DANGER_BTN)
        self.bf_btn.clicked.connect(lambda: self.start_sim("brute_force"))
        bf_layout.addWidget(self.bf_btn)
        bf_group.setLayout(bf_layout)
        sim_layout.addWidget(bf_group)
        
        # WPS Attack
        wps_group = QGroupBox("WPS PIN Attack Simulation")
        wps_layout = QVBoxLayout()
        wps_layout.addWidget(QLabel("Exploits weak WPS PINs."))
        wps_layout.addStretch()
        self.wps_btn = QPushButton("Simulate WPS Attack")
        self.wps_btn.setStyleSheet(DANGER_BTN)
        self.wps_btn.clicked.connect(lambda: self.start_sim("wps"))
        wps_layout.addWidget(self.wps_btn)
        wps_group.setLayout(wps_layout)
        sim_layout.addWidget(wps_group)
        
        main_layout.addLayout(sim_layout)

        # --- Terminal Output ---
        main_layout.addWidget(QLabel("Simulation Output:"))
        self.terminal = QPlainTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setStyleSheet(TERMINAL_STYLE)
        main_layout.addWidget(self.terminal)
        
        self.sim_progress = QProgressBar()
        self.sim_progress.hide()
        main_layout.addWidget(self.sim_progress)

        self.setLayout(main_layout)

    def check_password(self, text):
        if not text:
            self.pwd_bar.setValue(0)
            self.pwd_feedback.setText("")
            return
            
        res = evaluate_password(text)
        self.pwd_bar.setValue(res["score"])
        
        feedback_str = f"<b>Rating:</b> <span style='color:{res['color']}'>{res['rating']}</span><br>"
        feedback_str += f"<b>Est. time to crack:</b> {res['time_to_crack']}<br>"
        feedback_str += "<ul>" + "".join([f"<li>{f}</li>" for f in res["feedback"]]) + "</ul>"
        
        self.pwd_feedback.setText(feedback_str)

    def start_sim(self, sim_type):
        if self.sim_thread and self.sim_thread.isRunning():
            self.terminal.appendPlainText("[-] A simulation is already running.")
            return
            
        target = self.target_combo.currentText()
        self.terminal.clear()
        self.sim_progress.setValue(0)
        self.sim_progress.show()
        
        self.sim_thread = SimulationThread(sim_type, target)
        self.sim_thread.update_signal.connect(self.terminal.appendPlainText)
        self.sim_thread.progress_signal.connect(self.sim_progress.setValue)
        self.sim_thread.finished_signal.connect(self.sim_finished)
        self.sim_thread.start()
        
    def sim_finished(self, success, result):
        self.sim_progress.hide()
