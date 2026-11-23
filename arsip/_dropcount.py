import re, collections
d = open('/tmp/audit2_DASF.log','rb').read().decode('utf-8','replace')
lines = [l for l in d.splitlines() if 'drop' in l.lower()]
c = collections.Counter()
for l in lines:
    l = re.sub(r'^.*?DASF\s+', 'DASF ', l)
    l = re.sub(r'[0-9]+(?:\.[0-9]+)?', 'N', l)
    c[l[:120]] += 1
for k,v in c.most_common(20):
    print(v, k)
