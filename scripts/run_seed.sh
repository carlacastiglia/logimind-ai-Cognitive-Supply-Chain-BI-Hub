#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/../database"
pip install -q -r requirements.txt
python seed_logistics.py
