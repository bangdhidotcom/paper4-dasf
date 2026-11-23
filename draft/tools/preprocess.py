import os
import re

ROOT = r"E:\paper-4\research"
TEMP_DIR = os.path.join(ROOT, "draft", "tools", "_work")

CITATION_MAP = {
    'Akyildiz2002': '[1]', 'Akyildiz2005': '[2]', 'Coutinho2016GEDAR': '[3]', 
    'Haque2020': '[4]', 'Heidemann2011': '[5]', 'Luo2021': '[6]', 
    'Martin2015AquaSimNG': '[7]', 'Mhemed2022': '[8]', 'Noh2013VAPR': '[9]', 
    'Wahid2011EEDBR': '[10]', 'Wang2018EAVARP': '[11]', 'Xie2006VBF': '[12]', 
    'Xie2010HHVBF': '[13]', 'Yan2008DBR': '[14]'
}

def process_content(text):
    for key, val in CITATION_MAP.items():
        text = text.replace(f"[@{key}]", val)
    text = text.replace(r"\delta", "δ").replace(r"\Delta", "Δ").replace(r"\times", "×")
    text = text.replace(r"\approx", "≈").replace(r"\leq", "≤").replace(r"\geq", "≥")
    text = text.replace(r"\neq", "≠").replace(r"\mu", "μ").replace(r"\sigma", "σ")
    text = text.replace(r"\alpha", "α").replace(r"\beta", "β").replace(r"\to", "→")
    text = text.replace(r"\infty", "∞").replace(r"\text{X}", "X").replace(r"\left", "")
    text = text.replace(r"\right", "").replace(r"\,", "").replace(r"\;", "")
    text = text.replace(r"\sqrt{", "√").replace("$", "").replace("\\", "")
    text = re.sub(r"# BAB ([IVX]+):", r"# BAB \1", text)
    return text

# Bab 1 & 2
content = open(os.path.join(ROOT, "draft", "content_bab1_bab2_fixed.md"), encoding="utf-8").read()
parts = re.split(r"(# BAB II:)", content)
open(os.path.join(TEMP_DIR, "bab1.md"), 'w', encoding='utf-8').write(process_content(parts[0]))
open(os.path.join(TEMP_DIR, "bab2.md"), 'w', encoding='utf-8').write(process_content(parts[1] + parts[2]))

# Others
for f_name in ["bab3_draft.md", "bab4_results.md", "bab5_draft.md"]:
    text = open(os.path.join(ROOT, "draft", f_name), encoding="utf-8").read()
    open(os.path.join(TEMP_DIR, f_name), 'w', encoding='utf-8').write(process_content(text))
