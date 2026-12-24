#!/bin/bash
# usage: mv_get.sh URL OUT
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
curl -sS -L --max-time 50 -A "$UA" -o "$2" -w "%{http_code} %{content_type} %{size_download} %{url_effective}\n" "$1"
