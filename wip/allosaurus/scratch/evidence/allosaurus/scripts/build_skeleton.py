# builds evidence/allosaurus/skeleton.json from the parts in sk_parts/ (run again after every change)
import json,glob,importlib.util,os,datetime,sys
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
d={'part':'skeleton','species':'Allosaurus fragilis Marsh 1877','individual':'USNM 4734 (see individual.json)','axes':'x forward with x = 0 under the hip joints, y to the animal\'s left, z up from the ground; metres and degrees; measurements in mm unless stated','words':{'measured':'read in a paper, a data file or a scan, or measured on a figure with a scale','estimated':'scaled from another animal, read from a drawing, or computed from measured numbers; how is said','chosen':'not settled by evidence; range given'},
 'counting':'left and right are the animal\'s own; toes I (inner) to IV (outer), fingers I (inner, big claw) to III; vertebrae: C1-C9 neck, B1-B14 back, S1-S5 hip, Ca1-Ca50 tail (Gilmore counts 10 neck and 13 back vertebrae in some places: his no. 10 is B1 here)',
 'measurements':[],'outlines':{},'statements':[],'sources':[],'figures':[],'not_found':[],'conflicts':[],'recommendation':{}}
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/sk_parts/p*.py')):
    s=importlib.util.spec_from_file_location(os.path.basename(f)[:-3],f); mod=importlib.util.module_from_spec(s); s.loader.exec_module(mod); mod.part(d)
d['written']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def clean(o):
    import numpy as np
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,np.generic): return o.item()
    if isinstance(o,np.ndarray): return clean(o.tolist())
    return o
s=json.dumps(clean(d),ensure_ascii=False,indent=1); json.loads(s); open(EV+'skeleton.json.tmp','w').write(s); os.replace(EV+'skeleton.json.tmp',EV+'skeleton.json')
print({k:len(v) for k,v in d.items() if hasattr(v,'__len__')},len(s))
