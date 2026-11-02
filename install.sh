#!/usr/bin/env bash
# One-liner installer for expel
set -euo pipefail

echo "==> Installing expel in editable mode..."
python3 -m pip install --upgrade pip
python3 -m pip install -e .

echo "==> Verifying installation of expel..."
expel --help >/dev/null

echo "==> Installation complete! Run 'expel --help' to get started."
