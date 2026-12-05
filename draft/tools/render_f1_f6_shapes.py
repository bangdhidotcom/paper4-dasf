# -*- coding: utf-8 -*-
"""Update existing fields and render staged documents using installed Word."""
from pathlib import Path
import json
import sys
import time
import win32com.client
import argparse

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'draft/tools/_work/round12_f1_f6_shapes'

def run(only=None):
    manifest = json.loads((WORK/'manifest.json').read_text(encoding='utf-8'))
    report_path = WORK/'render_report.json'
    selected = [entry for entry in manifest if not only or Path(entry['stage']).name in only]
    if only and set(only) - {Path(entry['stage']).name for entry in selected}:
        raise ValueError('Requested document is not in the staging manifest')
    previous = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else []
    result = [entry for entry in previous if entry['docx'] not in {item['stage'] for item in selected}]
    app = win32com.client.DispatchEx('Word.Application')
    app.Visible = False
    app.DisplayAlerts = 0
    try:
        for entry in selected:
            path = Path(entry['stage'])
            print('OPEN', path, flush=True)
            doc = app.Documents.Open(str(path), ConfirmConversions=False, ReadOnly=False, AddToRecentFiles=False)
            try:
                doc.Repaginate()
                for toc in doc.TablesOfContents:
                    toc.Update()
                doc.Fields.Update()
                doc.Repaginate()
                # PAGEREF and TOC page results depend on the final pagination.
                for toc in doc.TablesOfContents:
                    toc.UpdatePageNumbers()
                doc.Fields.Update()
                doc.Save()
                pdf = path.with_suffix('.pdf')
                doc.ExportAsFixedFormat(str(pdf), 17)
                figures = []
                for i in range(1, doc.InlineShapes.Count+1):
                    shape = doc.InlineShapes.Item(i)
                    r = shape.Range
                    para = r.Paragraphs.Item(1)
                    following = para.Next()
                    figures.append({
                        'index': i, 'page': r.Information(3),
                        'width_pt': round(shape.Width, 2), 'height_pt': round(shape.Height, 2),
                        'caption': following.Range.Text.strip() if following is not None else '',
                        'caption_page': following.Range.Information(3) if following is not None else None,
                    })
                item = {'docx':str(path), 'pdf':str(pdf), 'pages':doc.ComputeStatistics(2),
                        'toc':doc.TablesOfContents.Count, 'figures':figures, 'tables':doc.Tables.Count}
                result.append(item)
                print(json.dumps(item, ensure_ascii=False), flush=True)
                report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
            finally:
                doc.Close(False)
    finally:
        app.Quit()
    return result

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', nargs='+', help='Exact staged DOCX filenames to render')
    run(parser.parse_args().only)
