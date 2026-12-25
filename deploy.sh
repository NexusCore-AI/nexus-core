#!/bin/bash
echo "[NEXUS CORE] Initializing deployment..."
pip install -r requirements.txt --quiet
echo "[NEXUS CORE] Dependencies installed."
nohup python3 cinema.py > cinema.log 2>&1 &
echo "[NEXUS CORE] Cinema engine started in background (PID: $!). Logs: cinema.log"
