#!/bin/bash

echo "===== Starting Build ====="

# create virtual environment
python3 -m venv venv

# activate environment
source venv/bin/activate

# install dependencies
pip install -r requirements.txt

echo "Dependencies installed"

# start application
python app.py