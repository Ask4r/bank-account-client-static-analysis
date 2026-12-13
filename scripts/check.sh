#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p reports
report=reports/results.md
printf '# Static analysis and tests\n' > "$report"

check() {
    printf '\n## %s\n\n' "$1" >> "$report"
    shift
    printf '\x60' >> "$report"
    printf '%s ' "$@" >> "$report"
    printf '\x60\n\n\x60\x60\x60text\n' >> "$report"
    status=0
    "$@" 2>&1 | tee -a "$report" || status=$?
    printf '\x60\x60\x60\n\nExit code: %d\n' "$status" >> "$report"
    return "$status"
}

check Black black --check --diff src tests
check Flake8 flake8 src --extend-ignore=CCR001
check 'Cognitive complexity' flake8 src --select=CCR001 --max-cognitive-complexity=7
check Pyrefly pyrefly check --config pyrefly.toml
check Vulture vulture src vulture_whitelist.py
check Bandit bandit -r src
check Pytest pytest -q
check 'Vulture on tests' vulture tests scripts/test_whitelist.py
check 'Bandit on tests' bandit -r tests -c scripts/bandit-tests.yaml
