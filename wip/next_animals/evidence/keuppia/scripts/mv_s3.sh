#!/bin/bash
# mv_s3.sh KEY OUT: one file of the open-access collection of PubMed Central
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
curl -sS -L --max-time 280 -A "$UA" -o "$2" -w "%{http_code} %{content_type} %{size_download}\n" "https://pmc-oa-opendata.s3.amazonaws.com/$1"; file "$2"
