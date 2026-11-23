import os
from docx import Document
import zipfile

def verify():
    report = []
    PER_BAB_DIR = r"E:\paper-4\research\draft\per_bab"
    for bab in sorted(os.listdir(PER_BAB_DIR)):
        path = os.path.join(PER_BAB_DIR, bab)
        doc = Document(path)
        text = "\n".join([p.text for p in doc.paragraphs])
        
        # Checks
        has_forbidden = any(char in text for char in ["**", "[@", "$", "|---|"])
        has_tables = len(doc.tables) > 0
        
        report.append(f"{bab}: Tables={has_tables}, Forbidden={has_forbidden}")
        
    with open(r"E:\paper-4\research\draft\DOCX_BUILD_REPORT.md", "w") as f:
        f.write("\n".join(report))
        
verify()
