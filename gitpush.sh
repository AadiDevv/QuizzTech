#!/bin/bash

if [ -z "$1" ]; then
  echo "Usage: $0 \"Message du commit\""
  exit 1
fi

COMMIT_MSG="$1"

# Récupère la branche courante
BRANCH=$(git rev-parse --abbrev-ref HEAD)

echo "Branche actuelle : $BRANCH"

git add .
git commit -m "$COMMIT_MSG"
git push gitlab "$BRANCH"
git push origin "$BRANCH"
