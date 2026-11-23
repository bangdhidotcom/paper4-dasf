import os
import subprocess

ROOT = r"E:\paper-4\research"
TEMP_DIR = os.path.join(ROOT, "draft", "tools", "_work")
PER_BAB_DIR = os.path.join(ROOT, "draft", "per_bab")
PANDOC = r"C:\Users\Bambang Adhi N\AppData\Local\Pandoc\pandoc.exe"
TEMPLATE = os.path.join(ROOT, "draft", "final", "202310370311484_Bambang Adhi Nurbiyanto.docx")

if not os.path.exists(PER_BAB_DIR):
    os.makedirs(PER_BAB_DIR)

files = [
    ("bab1.md", "Bab 1.docx"),
    ("bab2.md", "Bab 2.docx"),
    ("bab3_draft.md", "Bab 3.docx"),
    ("bab4_results.md", "Bab 4.docx"),
    ("bab5_draft.md", "Bab 5.docx")
]

for md_name, docx_name in files:
    md_path = os.path.join(TEMP_DIR, md_name)
    docx_path = os.path.join(PER_BAB_DIR, docx_name)
    cmd = [
        PANDOC,
        md_path,
        "-f", "markdown+pipe_tables",
        "-t", "docx",
        f"--reference-doc={TEMPLATE}",
        "-o", docx_path
    ]
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)

print("Pandoc conversion complete!")
