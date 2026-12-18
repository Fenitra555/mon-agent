#!/usr/bin/env bash
# Contrôles qualité : ruff, mypy et tests. À lancer avant chaque commit.
cd "$(dirname "$0")/.." || exit 1
[ -f venv/bin/activate ] && . venv/bin/activate

status=0

echo "== ruff =="
ruff check . || status=1

echo "== mypy =="
mypy 2>&1 | tail -n 3
[ "${PIPESTATUS[0]}" -eq 0 ] || status=1

echo "== tests =="
output=$(python -u -m unittest discover -s tests 2>&1)
echo "$output" | grep -E '^(Ran|OK|FAILED|FAIL:|ERROR:)'
echo "$output" | grep -q '^OK' || status=1

if [ "$status" -eq 0 ]; then
    echo "TOUT EST OK"
else
    echo "ÉCHEC : corrige avant de commiter"
fi
exit "$status"
