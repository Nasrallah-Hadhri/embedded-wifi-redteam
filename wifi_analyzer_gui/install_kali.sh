#!/bin/bash

echo "================================================="
echo "   WiFi Security Analyzer - Kali Linux Setup     "
echo "================================================="
echo ""

# Check if script is run as root, if not, warn the user
if [ "$EUID" -ne 0 ]; then
  echo "[!] Please run this script with sudo or as root."
  echo "    Command: sudo bash install_kali.sh"
  exit 1
fi

echo "[*] Updating package lists..."
apt-get update

echo "[*] Installing required system packages and Python dependencies..."
# Kali Linux manages python packages via apt to avoid breaking the system (PEP 668)
# We install PyQt5 and necessary networking tools directly through apt.
apt-get install -y python3-pyqt5 python3-pyqt5.qtwebengine network-manager wireless-tools net-tools iproute2

echo "[*] Making main script executable..."
chmod +x main.py

echo ""
echo "================================================="
echo "                 Setup Complete!                 "
echo "================================================="
echo "You can now run the application using:"
echo "  sudo python3 main.py"
echo "or simply:"
echo "  ./main.py"
