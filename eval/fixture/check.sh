#!/bin/bash
# Full check: the top-level tests and the tests/ folder.
set -e
cd "$(dirname "$0")"
python3 -m unittest -q 2>&1
python3 -m unittest discover -s tests -t . -q 2>&1
echo "check: all passed"
