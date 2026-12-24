#!/bin/bash
# pmc.sh PMCID FOLDER : full text XML (Europe PMC), plain text and the open-access package with the figures (NCBI) into papers/FOLDER
P=/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/$2; mkdir -p "$P"; cd "$P" || exit 1
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
curl -sS -L -m 58 -A "$UA" -o fulltext.xml -w "xml %{http_code} %{size_download}\n" "https://www.ebi.ac.uk/europepmc/webservices/rest/$1/fullTextXML" 2>&1
python3 -I - <<'PY'
import re,html
t=open('fulltext.xml',encoding='utf8',errors='replace').read()
t=re.sub(r'</(p|title|label|caption|td|th|tr|sec|ref|article-title)>',r'\n',t)
t=re.sub(r'<[^>]+>',' ',t); t=html.unescape(t); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
open('fulltext.txt','w').write(t); print('text',len(t))
PY
L=$(curl -sS -L -m 40 -A "$UA" "https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id=$1" 2>&1); echo "$L" | head -c 700; echo
F=$(echo "$L" | grep -o 'href="[^"]*tar.gz"' | head -1 | sed 's/href="//;s/"$//;s#^ftp:#https:#')
[ -n "$F" ] && mkdir -p oa && curl -sS -L -m 58 -A "$UA" -o oa/pkg.tar.gz -w "pkg %{http_code} %{size_download}\n" "$F" 2>&1 && (cd oa && tar -xzf pkg.tar.gz --strip-components=1 --no-same-owner 2>&1 | tail -2; rm -f pkg.tar.gz; ls -la | awk '{print $5,$9}' | head -60)
