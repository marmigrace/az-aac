#!/usr/bin/env bash
# Check every Mermaid diagram parses and every draw.io file is valid XML.
# Needs mmdc and xmllint. Run from the repository root.
set -euo pipefail

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# CI runners cannot use Chromium's sandbox. The runner is disposable and the
# job has a read-only token and no secrets.
printf '{"args":["--no-sandbox"]}\n' > "$work/puppeteer.json"

failed=0
while IFS= read -r file; do
  if [[ $file == *.md ]]; then
    grep -qE '^[[:space:]]*```mermaid' "$file" || continue
    out="$work/out.md"
  else
    out="$work/out.svg"
  fi
  if ! mmdc -q -p "$work/puppeteer.json" -i "$file" -o "$out" >/dev/null; then
    echo "mermaid: $file failed"
    failed=1
  fi
done < <(git ls-files '*.md' '*.mmd')

while IFS= read -r file; do
  xmllint --noout "$file" || failed=1
  if [[ $file == *.drawio && ! -f "$file.svg" ]]; then
    echo "drawio: $file has no $file.svg"
    failed=1
  fi
done < <(git ls-files '*.drawio' '*.drawio.svg')

if ((failed)); then
  echo "diagrams: FAILED"
  exit 1
fi
echo "diagrams: OK"
