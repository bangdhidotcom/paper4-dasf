# -*- coding: utf-8 -*-
"""Ekspor PDF dari docx (buka read-only agar tidak bentrok dengan Word user)."""
import time, os
import win32com.client

def log(m):
    print(f'[{time.strftime("%H:%M:%S")}] {m}', flush=True)

DOCX = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.docx'
PDF  = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.pdf'

log('buka Word (instance baru)...')
word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(DOCX, ReadOnly=True, AddToRecentFiles=False)
    log('terbuka read-only')
    doc.Repaginate()
    log('halaman = %d' % doc.ComputeStatistics(2))
    if os.path.exists(PDF):
        try: os.remove(PDF)
        except Exception: pass
    doc.ExportAsFixedFormat(PDF, 17)
    log('PDF: %s (%d bytes)' % (PDF, os.path.getsize(PDF) if os.path.exists(PDF) else 0))
    doc.Close(SaveChanges=False)
finally:
    word.Quit()
    log('Word ditutup')
