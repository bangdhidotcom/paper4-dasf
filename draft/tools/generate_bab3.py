# -*- coding: utf-8 -*-
import sys
from pathlib import Path

# Add paths to enable imports
sys.path.insert(0, r"E:\paper-4\research\draft\tools")
sys.path.insert(0, r"E:\paper-4\research\draft\tools\jump2")

# Import required functions
from fig_studio_bab3 import (
    fig3_1_alur_penelitian, fig3_2_topologi_void,
    fig3_3_matriks_eksperimen, fig3_4_dua_level_dasf
)
from fig_lib import verify, emit
from diagram_studio_v2 import fig11, fig12, fig21
from geometry_audit import audit

# Ensure directory exists
GAM = Path(r"E:\paper-4\research\draft\gambar")
GAM.mkdir(parents=True, exist_ok=True)

print("Running generation & audit for Bab 3 figures...")

# List of figures to generate (excluding 3_3 as requested)
figs = [
    (fig3_1_alur_penelitian, "fig3_1_alur_penelitian", 301, "AlurPenelitian"),
    (fig3_2_topologi_void, "fig3_2_topologi_void", 302, "TopologiVoid"),
    (fig3_4_dua_level_dasf, "fig3_4_dua_level_dasf", 304, "DuaLevelDASF"),
]

for fn, base, doc_id, name in figs:
    print(f"\n--- Generating {base} ---")
    try:
        dg = fn()
        # Verify and Emit
        if verify(dg, base):
            emit(dg, base, doc_id, name)
            print(f"Emitted {base} successfully.")
        else:
            print(f"VERIFY FAILED for {base}")
    except Exception as e:
        print(f"Error generating {base}: {e}")

print("\nRunning geometry audit on all usable figures...")
audit("fig1_1", fig11())
audit("fig1_2", fig12())
audit("fig2_1", fig21())
audit("fig3_1", fig3_1_alur_penelitian())
audit("fig3_2", fig3_2_topologi_void())
audit("fig3_4", fig3_4_dua_level_dasf())
