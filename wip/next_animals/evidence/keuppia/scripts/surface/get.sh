#!/bin/bash
# get.sh <short-name> <file> <url> : download one file into papers/<short-name>/<file>
base=/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers
mkdir -p "$base/$1"
curl -sSL --max-time 55 -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36" \
  -o "$base/$1/$2" -w "%{http_code} %{content_type} %{size_download} %{url_effective}\n" "$3"
file "$base/$1/$2" | cut -c1-200
