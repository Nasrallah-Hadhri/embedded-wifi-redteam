#!/usr/bin/env python3
"""
WiFi Security Analyzer - Educational Tool
=========================================
An educational cybersecurity tool for understanding WiFi vulnerabilities.
All demonstrations are simulations only — no real attacks are performed.
"""

import sys
import os

# Ensure we can import from project root
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QFontDatabase

from ui.main_window import MainWindow


def main():
    # Enable High DPI support
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("WiFi Security Analyzer")
    app.setApplicationDisplayName("WiFi Security Analyzer — Educational Tool")
    app.setApplicationVersion("1.0.0")

    # Set app-level font
    font = QFont("Consolas", 12)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
