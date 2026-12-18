#!/usr/bin/env python3
"""Render ulang PNG/XML aset fig3_1 + fig4_1 TANPA menyuntik DOCX.

Alasan: fig_studio_bab3/bab4 memuat figur stale (MatriksEksperimen,
DuaLevelGDSF, DeltaPDR) yang tidak ada di DOCX — main-nya akan menyuntik
figur baru yang salah. Kedua figur ini sudah ada di DOCX (docPr
AlurPenelitian/PDRSkenario, sudah ter-sed GDSF) sehingga cukup render ulang
asetnya agar PNG tidak lagi menampilkan teks DASF lama.
"""
import sys
from pathlib import Path

ROOT = Path(r"E:\paper-4\research")
HERE = ROOT / "draft" / "tools"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "jump2"))

from fig_lib import verify, emit  # noqa: E402
import fig_studio_bab3 as b3  # noqa: E402
import fig_studio_bab4 as b4  # noqa: E402

JOBS = [
    (b3.fig3_1_alur_penelitian, "fig3_1_alur_penelitian", 301, "AlurPenelitian"),
    (b4.fig4_1, "fig4_1_pdr_skenario", 401, "PDRSkenario"),
]

rc = 0
for fn, base, doc_id, name in JOBS:
    dg = fn()
    if not verify(dg, base):
        print("GAGAL verify:", base)
        rc = 1
        continue
    emit(dg, base, doc_id, name)
    print("OK render-only:", base)

sys.exit(rc)
