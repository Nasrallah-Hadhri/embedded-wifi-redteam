"""Attack simulator - visual animations for educational purposes."""

import random
import time
from PyQt5.QtCore import QObject, pyqtSignal, QThread

class SimulationThread(QThread):
    """Background thread to run simulated attacks without freezing UI."""
    update_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, sim_type: str, target: str = ""):
        super().__init__()
        self.sim_type = sim_type
        self.target = target
        self._is_running = True

    def run(self):
        if self.sim_type == "brute_force":
            self._sim_brute_force()
        elif self.sim_type == "deauth":
            self._sim_deauth()
        elif self.sim_type == "wps":
            self._sim_wps()

    def stop(self):
        self._is_running = False

    def _sim_brute_force(self):
        self.update_signal.emit(f"[*] Starting simulated brute force on {self.target}...")
        words = ["admin", "password", "123456", "qwerty", "wifi123", "letmein", "secret"]
        
        for i in range(101):
            if not self._is_running:
                self.update_signal.emit("[-] Simulation aborted.")
                self.finished_signal.emit(False, "Aborted")
                return
                
            self.progress_signal.emit(i)
            
            if i % 10 == 0 and i < 100:
                word = random.choice(words) + str(random.randint(1, 99))
                self.update_signal.emit(f"Trying: {word} ... [FAILED]")
                
            time.sleep(0.05)
            
        self.update_signal.emit("[+] CRACKED! Password is: password123")
        self.update_signal.emit("Note: This was a simulation.")
        self.finished_signal.emit(True, "password123")

    def _sim_deauth(self):
        self.update_signal.emit(f"[*] Simulating deauthentication attack on {self.target}...")
        self.update_signal.emit("[*] Sending spoofed management frames...")
        
        for i in range(1, 21):
            if not self._is_running:
                return
            
            self.progress_signal.emit(i * 5)
            self.update_signal.emit(f"Sending DeAuth packet {i}/20 to broadcast...")
            time.sleep(0.2)
            
        self.update_signal.emit("[+] Attack simulation complete.")
        self.update_signal.emit("[*] Waiting for WPA handshake capture...")
        time.sleep(1)
        self.update_signal.emit("[+] Handshake captured successfully! (Simulated)")
        self.finished_signal.emit(True, "Handshake Captured")

    def _sim_wps(self):
        self.update_signal.emit(f"[*] Simulating WPS PIN attack on {self.target}...")
        
        for i in range(101):
            if not self._is_running:
                return
            
            self.progress_signal.emit(i)
            
            if i % 20 == 0:
                pin = f"{random.randint(10000000, 99999999)}"
                self.update_signal.emit(f"Trying PIN: {pin} ... [NACK]")
                
            time.sleep(0.08)
            
        self.update_signal.emit("[+] PIN Found! 12345670")
        self.update_signal.emit("[+] WPA PSK: SuperSecretWifi")
        self.finished_signal.emit(True, "SuperSecretWifi")
