#!/usr/bin/env bash
set -euo pipefail
python3 src/tahmin.py --mod test --test-seti "$TEST_SETI" --sonuc "$CIKTI_DIZINI/sonuc.json"
