#!/usr/bin/env python3
import glob, os, shutil
src='/tmp/pair30p'; dst='/home/xsar/matrix4'
n=0
for f in glob.glob(src+'/*_*.json'):
    b=os.path.basename(f)
    v,p,s = b[:-5].rsplit('_',2)
    d=os.path.join(dst,'SPARSE',v); os.makedirs(d,exist_ok=True)
    out=os.path.join(d,f'{p}_{s}.json')
    if not os.path.exists(out):
        shutil.copy2(f,out); n+=1
print('copied',n)
