#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 src/izle.py --motor "${BAHRIROTA_MOTOR:-onnx}" --mod test \
    --test-seti "${TEST_SETI:-test-seti}" \
    --sonuc "${CIKTI_DIZINI:-.}/sonuc.json"
