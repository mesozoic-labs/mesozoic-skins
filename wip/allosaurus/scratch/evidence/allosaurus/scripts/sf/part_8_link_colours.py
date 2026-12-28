from base import *
import re
# put the sRGB numbers beside every colour name used in the skin map and in the table, and refuse a name that the colour table lacks
T={r['name']:r for r in REC['colours']['table']}
for r in REC['skin_map']:
    n=[x.strip() for x in r['colour'].split(',')]; assert all(x in T for x in n),(r['region'],n)
    r['colour_srgb']={x:T[x]['srgb'] for x in n}; r['colour_status']='chosen'
for r in REC['table_horn_lips_eyes']['rows']:
    n=[x for x in T if re.search(r'(?<![a-z_])'+x+r'(?![a-z_])',r['colour']) and not (x=='back' and r['part']=='lining of the mouth')]; assert n,r['part']
    r['colour_srgb']={x:T[x]['srgb'] for x in n}
