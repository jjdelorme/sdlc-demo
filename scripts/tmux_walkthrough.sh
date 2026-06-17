#!/usr/bin/env bash
set -e

# Clear any previous checklist demo file state
rm -f plans/checklist_demo.md

# Execute the advanced Python terminal driver
python3 scripts/tmux_driver_hybrid.py
