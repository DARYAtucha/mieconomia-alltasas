#!/usr/bin/env bash
# Publica el contenido de data/ en la rama "data" con UN solo commit (se reescribe
# cada vez), para que el historial del repo no crezca con 288 commits al dia.
# Uso: publish.sh <url-remoto> [rama] [carpeta]
set -euo pipefail
REMOTE="$1"
BRANCH="${2:-data}"
DIR="${3:-data}"

cd "$DIR"
rm -rf .git
git init -q -b "$BRANCH"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A
git commit -q -m "tasas: $(date -u +%Y-%m-%dT%H:%MZ)"
git push -q --force "$REMOTE" "$BRANCH"
echo "Publicado en la rama $BRANCH"
