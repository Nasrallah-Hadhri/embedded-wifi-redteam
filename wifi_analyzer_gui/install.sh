#!/bin/bash
echo "Installing WiFi Security Analyzer dependencies..."
sudo apt-get update
sudo apt-get install -y python3-pyqt5 network-manager wireless-tools
pip3 install -r requirements.txt
echo "Done! Run with: python3 main.py"
