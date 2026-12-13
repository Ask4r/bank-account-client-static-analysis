#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
files=(src tests server/*.jar scripts reports .github .flake8 .gitignore
       requirements*.txt pyrefly.toml pytest.ini vulture_whitelist.py)
if [[ -f GitHubURL.txt ]]; then files+=(GitHubURL.txt); fi
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
zip -qr "$stage/task6-submission.zip" "${files[@]}" -x '*/__pycache__/*' '*.pyc' '*/.DS_Store'
mv "$stage/task6-submission.zip" task6-submission.zip
