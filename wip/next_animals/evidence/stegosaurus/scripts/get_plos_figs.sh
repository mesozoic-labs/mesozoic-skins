#!/bin/bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
for n in "$@"; do
  f=g$n.png
  if [ ! -s "$f" ]; then
    curl -sS -L -m 120 -A "$UA" -o "$f.part" -w "$n %{http_code} %{size_download}\n" "https://journals.plos.org/plosone/article/figure/image?size=large&id=10.1371/journal.pone.0138352.g$n" && file "$f.part" | grep -q PNG && mv "$f.part" "$f"
    sleep 2
  fi
done
echo done
