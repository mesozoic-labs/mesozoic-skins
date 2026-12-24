#!/bin/bash
# mv_vid.sh URL OUT: fetch one supplementary video, with a few slow tries when the server is busy
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
for i in 1 2 3 4; do
  r=$(curl -sS -L --max-time 240 -A "$UA" -o "$2" -w "%{http_code} %{content_type} %{size_download}" "$1"); echo "$r $1"
  case "$r" in 200*) file "$2"; exit 0;; 4*) exit 1;; esac
  sleep $((i*15))
done
