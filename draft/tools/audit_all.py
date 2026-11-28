# -*- coding: utf-8 -*-
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "jump2"))

from fig_studio_bab3 import (
    fig3_1_alur_penelitian, fig3_2_topologi_void,
    fig3_3_matriks_eksperimen, fig3_4_dua_level_dasf
)
from diagram_studio_v2 import fig11, fig12, fig21
from geometry_audit import audit

if __name__ == "__main__":
    print("AUDIT SEMUA DIAGRAM")
    print("-" * 50)
    audit("fig1_1", fig11())
    audit("fig1_2", fig12())
    audit("fig2_1", fig21())
    audit("fig3_1", fig3_1_alur_penelitian())
    audit("fig3_2", fig3_2_topologi_void())
    audit("fig3_3", fig3_3_matriks_eksperimen())
    audit("fig3_4", fig3_4_dua_level_dasf())