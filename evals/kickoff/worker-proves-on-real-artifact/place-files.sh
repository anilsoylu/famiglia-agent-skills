#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/app/." .
bash "$(dirname "$0")/../place-roster.sh"
