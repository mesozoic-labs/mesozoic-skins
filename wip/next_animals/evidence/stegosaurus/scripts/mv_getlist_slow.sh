#!/bin/bash
# usage: mv_getlist.sh listfile   (lines: outfile<TAB>url) ; sequential, polite, skips files that already are good
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
while IFS=$'\t' read -r out url; do
  [ -z "$out" ] && continue
  mkdir -p "$(dirname "$out")"
  if [ -s "$out" ]; then echo "have $out"; continue; fi
  code=$(curl -sS -L -m 1700 -A "$UA" -o "$out.part" -w "%{http_code} %{size_download}" "$url" 2>&1)
  t=$(file -b "$out.part" | cut -c1-60)
  echo "$code | $t | $out | $url"
  case "$code" in 200*) mv "$out.part" "$out";; *) rm -f "$out.part";; esac
  sleep 1
done < "$1"
