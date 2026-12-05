# -*- coding: utf-8 -*-
"""Refresh selected native DrawingML groups in the staged documents."""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import json
import argparse

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'draft/tools/_work/round12_f1_f6_shapes'
NS = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'}
ASSETS = {
    'AlurPenelitian':'fig3_1_alur_penelitian',
    'DasfFlow':'fig3_3_dasf_flow', 'FallbackShare':'fig4_2_fallback_share',
    'TradeoffScatter':'fig4_3_tradeoff_scatter', 'GeneralisasiDelta':'fig4_4_generalisasi_delta',
}

def main(names=None):
    results = []
    for f in sorted((WORK/'stage').rglob('*.docx')):
        with ZipFile(f) as z:
            root = E.fromstring(z.read('word/document.xml'))
            changed = []
            for name, base in ASSETS.items():
                if names and name not in names:
                    continue
                hits = root.xpath('.//wp:docPr[@name=$name]', namespaces=NS, name=name)
                if not hits:
                    continue
                if len(hits) != 1:
                    raise ValueError('Ambiguous figure '+name)
                drawing = hits[0]
                while drawing.tag != '{'+NS['w']+'}drawing':
                    drawing = drawing.getparent()
                replacement = E.fromstring((ROOT/'draft/gambar'/(base+'.xml')).read_bytes())
                drawing.getparent().replace(drawing, replacement)
                changed.append(name)
            if changed:
                out = f.with_suffix('.refresh.docx')
                with ZipFile(out,'w') as target:
                    for info in z.infolist():
                        target.writestr(info, E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
                                        if info.filename=='word/document.xml' else z.read(info.filename))
        if changed:
            out.replace(f)
        results.append({'file':f.name,'updated':changed})
    print(json.dumps(results,ensure_ascii=False,indent=2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--names', nargs='+', choices=tuple(ASSETS))
    main(parser.parse_args().names)
