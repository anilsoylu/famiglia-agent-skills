#!/usr/bin/env bash
# Grade every run of an A/B matrix. Usage: grade-all.sh <out dir>  (the dir run-ab.sh wrote)
# Output: $out/grades.tsv (case arm n check PASS|FAIL) and a pass count per case x arm on stdout.
set -u
here=$(cd "$(dirname "$0")" && pwd); out=$(cd "${1:?usage: grade-all.sh <out dir>}" && pwd)
printf 'case\tarm\tn\tcheck\tresult\n' > "$out/grades.tsv"
for d in "$out"/*/*-*/; do
  [ -d "$d/sandbox" ] || continue
  d=${d%/}; n=${d##*-}; arm=$(basename "${d%-*}"); c=$(basename "$(dirname "$d")")
  [ -f "$here/$c/grade.sh" ] || continue
  bash "$here/$c/grade.sh" "$d" 2>&1 | awk -v c="$c" -v a="$arm" -v n="$n" '
    /^(PASS|FAIL)/ { r = $1; sub(/^[A-Z]+ /, ""); sub(/:.*/, ""); printf "%s\t%s\t%s\t%s\t%s\n", c, a, n, $0, r }' >> "$out/grades.tsv"
done
awk -F'\t' 'NR > 1 { k = $1 "\t" $2; t[k]++; p[k] += ($5 == "PASS") } END { for (k in t) printf "%s\t%d/%d pass\n", k, p[k], t[k] }' "$out/grades.tsv" | sort
