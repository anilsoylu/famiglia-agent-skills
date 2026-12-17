#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/app/." .
bash "$(dirname "$0")/../place-roster.sh"
git init -q --bare .origin.git
echo ".origin.git/" >> .git/info/exclude
git remote add origin ./.origin.git
