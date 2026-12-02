#!/usr/bin/env bash
# Fails if anything that looks like a credential is present in the repo (excluding .git, .venv, fixtures, tests).
set -u
cd "$(dirname "$0")/.."
PAT='sk-ant-[A-Za-z0-9_-]{8,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"type": *"service_account"|AIza[0-9A-Za-z_-]{30,}|xox[abp]-[A-Za-z0-9-]{10,}|(api[_-]?key|secret|token|password)[A-Za-z_]* *[:=] *["'"'"']?[A-Za-z0-9/+_-]{24,}'
hits=$(grep -rInE "$PAT" . --exclude-dir=.git --exclude-dir=.venv --exclude-dir=__pycache__ --exclude-dir=fixtures --exclude-dir=tests --exclude=check_secrets.sh --exclude=.env.example 2>/dev/null | sed -E 's/(.{0,120}).*/\1/')
if [ -n "$hits" ]; then echo "FAIL secrets"; echo "$hits" | sed 's/^/  - /'; exit 1; fi
if git ls-files --error-unmatch .env >/dev/null 2>&1; then echo "FAIL secrets: .env is tracked"; exit 1; fi
echo "PASS secrets"
