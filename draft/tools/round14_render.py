# -*- coding: utf-8 -*-
"""Render round14: update field/TOC + ekspor PDF untuk 3 dokumen hasil patch."""
import sys, json, time
from pathlib import Path
import win32com.client

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(r"E:\paper-4\research")
STAGE = ROOT / "draft/tools/_work/round14_pdr_energy/stage"
TARGETS = [
    STAGE / "per_bab/Bab 3.docx",
    STAGE / "per_bab/Bab 4.docx",
    list((STAGE / "final").glob("*.docx"))[0],
]

app = win32com.client.DispatchEx("Word.Application")
app.Visible = False
app.DisplayAlerts = 0
report = []
try:
    for path in TARGETS:
        print("OPEN", path.name, flush=True)
        doc = app.Documents.Open(str(path), ConfirmConversions=False,
                                 ReadOnly=False, AddToRecentFiles=False)
        try:
            doc.Repaginate()
            for toc in doc.TablesOfContents:
                toc.Update()
            doc.Fields.Update()
            doc.Repaginate()
            for toc in doc.TablesOfContents:
                toc.UpdatePageNumbers()
            doc.Fields.Update()
            doc.Save()
            pdf = path.with_suffix(".pdf")
            doc.ExportAsFixedFormat(str(pdf), 17)
            figures = []
            for i in range(1, doc.InlineShapes.Count + 1):
                sh = doc.InlineShapes.Item(i)
                r = sh.Range
                para = r.Paragraphs.Item(1)
                nxt = para.Next()
                figures.append({
                    "index": i, "page": r.Information(3),
                    "width_pt": round(sh.Width, 2), "height_pt": round(sh.Height, 2),
                    "caption": nxt.Range.Text.strip() if nxt is not None else "",
                    "caption_page": nxt.Range.Information(3) if nxt is not None else None,
                })
            item = {"docx": str(path), "pdf": str(pdf),
                    "pages": doc.ComputeStatistics(2),
                    "toc": doc.TablesOfContents.Count,
                    "figures": figures, "tables": doc.Tables.Count}
            report.append(item)
            print(json.dumps(item, ensure_ascii=False), flush=True)
        finally:
            doc.Close(False)
finally:
    app.Quit()
(ROOT / "draft/tools/_work/round14_pdr_energy/render_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("RENDER SELESAI")
