#!/usr/bin/env python3
"""Samakan salinan dokumentasi code/ns-3.42/ns3 dengan fix dest run (sama dengan WSL)."""
import re

P = r'code\ns-3.42\ns3'
src = open(P, encoding='utf-8', errors='surrogateescape').read()
pat = re.compile(r'(parser_run\.add_argument\(\n(\s*)"target",)', re.M)
m = pat.search(src)
if m:
    src = pat.sub('parser_run.add_argument(\n%s"run",' % m.group(2), src, count=1)
    open(P, 'w', encoding='utf-8', errors='surrogateescape').write(src)
    print('PATCHED code/ns-3.42/ns3')
elif re.search(r'parser_run\.add_argument\(\n\s*"run",', src):
    print('SUDAH BENAR (dest run)')
else:
    print('POLA TIDAK DITEMUKAN - cek manual')
