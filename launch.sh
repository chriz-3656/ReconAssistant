#!/bin/bash
# Professional Launcher Wrapper for ReconAssistant

DIR=$(dirname "$(readlink -f "$0")")
cd "$DIR"

if [ -d "venv" ]; then
    source venv/bin/activate
fi

python3 recon.py
