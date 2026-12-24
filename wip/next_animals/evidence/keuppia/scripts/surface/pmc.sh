#!/bin/bash
# pmc.sh <short-name> <PMCID> [max-size-bytes] : official PMC Cloud Service (AWS open data) copy of an open-access article
base=/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers
max=${3:-15000000}
mkdir -p "$base/$1"; cd "$base/$1"
H=https://pmc-oa-opendata.s3.amazonaws.com
curl -sS --max-time 25 "$H/?list-type=2&prefix=$2.&max-keys=200" -o _list.xml
python3 -I - "$2" "$max" <<'PY' > _keys.txt
import re,sys
t=open('_list.xml',encoding='utf-8',errors='ignore').read()
for k,s in re.findall(r'<Key>(.*?)</Key>.*?<Size>(\d+)</Size>',t,flags=re.S):
    if int(s)<=int(sys.argv[2]) and not k.endswith(('.mp4','.avi','.mov','.mpg','.zip','.wmv')):
        print(k)
    else:
        print('#skip',k,s)
PY
if ! grep -qv '^#' _keys.txt; then echo "$1 $2: nothing in open data"; cat _keys.txt; exit 1; fi
grep -v '^#' _keys.txt | while read k; do f=$(basename "$k"); [ -s "$f" ] || curl -sS --max-time 50 -o "$f" "$H/$k"; done
n=$(ls | wc -l); echo "$1 $2: $n files"; grep '^#' _keys.txt
x=$(ls *.xml | grep -v _list | head -1)
python3 -I /tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface/xml2txt.py "$x" full.txt
grep -o '"license[^,]*' *.json | head -3
