# `experiment/` — ⚠️ ARSIP RENCANA Phase 7 (USANG)

Seluruh dokumen di folder ini adalah **rencana awal penelitian (28 Oktober 2026, "Phase 7")** yang
**tidak pernah dieksekusi apa adanya**. Ciri-cirinya sudah berbeda dengan penelitian final:

| Isi di folder ini (rencana) | Penelitian final (yang benar) |
|---|---|
| 5–11 protokol pembanding | 4 protokol (DBR, EEDBR, VBF, DGSF) |
| 7.500–14.400 run | **1.080 run** (+ 108 run generalisasi) |
| ANOVA / Kruskal-Wallis + Tukey, bootstrap 10.000 | Wilcoxon berpasangan + CI t(df=29) |
| Docker, Zenodo, path `implementation\` | `setup.sh` + WSL2, output `ws_results/` |

**Jangan dirujuk sebagai protokol eksekusi.** Sumber kebenaran metodologi:

- `../buku-sakti-pedoman-penelitian-dgsf.md` §5–§8 (pedoman)
- `../draft/bab3_draft.md` (Bab III tesis)
- `../REPRODUCE.md` (panduan reproduksi)
