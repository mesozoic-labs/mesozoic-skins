"""usage: mv_epmc.py PMCID folder  -- full text xml from Europe PMC, plus plain text (movement part)."""
import subprocess, sys, re, html, os
pmc, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
u = f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML'
p = os.path.join(out, 'fulltext.xml')
r = subprocess.run(['curl', '-sS', '-L', '-m', '50', '-A', 'Mozilla/5.0', '-o', p, '-w', '%{http_code} %{size_download}', u], capture_output=True, text=True)
print(pmc, r.stdout, r.stderr[:200])
s = open(p, encoding='utf8', errors='replace').read()
i = s.find('<ref-list')
body = s
body = re.sub(r'<(title|label)>', '\n## ', body)
body = re.sub(r'</(title|label|p|tr|caption|sec)>', '\n', body)
body = re.sub(r'</t[dh]>', ' | ', body)
body = re.sub(r'<[^>]+>', '', body)
body = html.unescape(body)
body = re.sub(r'[ \t]+', ' ', body)
body = re.sub(r'\n\s*\n+', '\n', body)
open(os.path.join(out, 'fulltext.txt'), 'w').write(body)
print(len(body))
