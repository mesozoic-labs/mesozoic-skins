#!/bin/bash
# get.sh URL OUTFILE : one quiet download with a generic browser User-Agent; prints code, size, type
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
curl -sS -L -m 58 --compressed -A "${UA3:-$UA}" -o "$2" -w "%{http_code} %{size_download} %{content_type} %{url_effective}\n" "$1" 2>&1
file -b "$2" | cut -c1-120
