#!/bin/bash
# make_texts.sh BODY_COMMIT: writes correct_texts.js with the task filled in
set -e
S=/tmp/claude-0/s/175075497205/scratchpad
[ -n "$1" ] || { echo "name the last commit of the body"; exit 2; }
python3 - "$1" <<'P'
import sys
S='/tmp/claude-0/s/175075497205/scratchpad'
task=open(S+'/labs/allo/args_texts.json').read().replace('@@BODY@@',sys.argv[1])
s=open(S+'/labs/correct_4.js').read()
assert s.count('} = args')==1
s=s.replace("name: 'correct-model-proportions'","name: 'allosaurus-texts-and-website'")
s=s.replace("description: 'Correct one main-repo model to the checked proportions: build, dependents, texts, independent reviews, fixes, final check'","description: 'Allosaurus training model: pictures, texts and website pages for the corrected body, with independent reviews, corrections and a final check'")
s=s.replace('} = args','} = TASK')
cut=s.index('const { animal')
s=s[:cut]+'const TASK = '+task+'\n\n'+s[cut:]
open(S+'/labs/allo/correct_texts.js','w').write(s)
P
/opt/node24/bin/node -e "const fs=require('fs');let s=fs.readFileSync('$S/labs/allo/correct_texts.js','utf8').replace('export const meta','const meta');new (Object.getPrototypeOf(async function(){}).constructor)('agent','parallel','pipeline','phase','log','args','budget','workflow',s);console.log('parses')"
