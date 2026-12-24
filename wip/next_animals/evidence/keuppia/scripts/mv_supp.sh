#!/bin/bash
# mv_supp.sh PMCID shortname : Europe PMC inline images + supplementary files of an open paper, unpacked with python zipfile into papers/<short>/inline
P=/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/$2; mkdir -p $P/inline
curl -sS -L --max-time 400 -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36" -o $P/inline.zip -w "%{http_code} %{content_type} %{size_download}\n" "https://www.ebi.ac.uk/europepmc/webservices/rest/$1/supplementaryFiles?includeInlineImage=true"
python3 -I - "$P" <<'PY'
import sys,zipfile,os
p=sys.argv[1]
try:
    z=zipfile.ZipFile(p+"/inline.zip")
except Exception as e:
    print("not a zip",e, open(p+"/inline.zip","rb").read(200)); sys.exit()
for i in z.infolist():
    n=os.path.basename(i.filename)
    if not n: continue
    ok=n.lower().endswith((".jpg",".jpeg",".png",".gif",".tif",".tiff",".pdf",".xlsx",".csv",".docx",".txt",".xls"))
    print(i.file_size,n,"" if ok else "(skipped)")
    if ok and i.file_size<60e6: open(os.path.join(p,"inline",n),"wb").write(z.read(i))
PY
