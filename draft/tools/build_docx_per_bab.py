import sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_docx(template_path, output_path, content_text):
    doc = Document(template_path)
    body = doc.element.body
    sectPr = body.xpath('./w:sectPr')
    body.clear()
    if sectPr:
        body.append(sectPr[0])

    lines = content_text.split('\n')
    for line in lines:
        line = line.strip()
        if not line: continue
        if line.startswith('# '):
            p = doc.add_paragraph(line[2:].upper())
            p.style = 'Heading 1'
        elif line.startswith('## '):
            p = doc.add_paragraph(line[3:])
            p.style = 'Heading 2'
        elif line.startswith('### '):
            p = doc.add_paragraph(line[4:])
            p.style = 'Heading 3'
        else:
            p = doc.add_paragraph(line)
            p.style = 'Normal'
            
    doc.save(output_path)

def split_bab1_2():
    with open(r'E:\paper-4\research\draft\content_bab1_bab2_fixed.md', 'r', encoding='utf-8') as f:
        content = f.read()
    
    parts = content.split('# BAB II: TINJAUAN PUSTAKA')
    
    template = r'E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx'
    
    # Save Bab 1
    create_docx(template, r'E:\paper-4\research\draft\per_bab\Bab 1.docx', parts[0])
    
    # Save Bab 2 (Add heading back)
    bab2_content = '# BAB II: TINJAUAN PUSTAKA\n' + parts[1]
    create_docx(template, r'E:\paper-4\research\draft\per_bab\Bab 2.docx', bab2_content)

def build_all():
    split_bab1_2()
    template = r'E:\paper-4\research\draft\final\202310370311484_Bambang Adhi Nurbiyanto.docx'
    
    files = {
        r'E:\paper-4\research\draft\bab3_draft.md': r'E:\paper-4\research\draft\per_bab\Bab 3.docx',
        r'E:\paper-4\research\draft\bab4_results.md': r'E:\paper-4\research\draft\per_bab\Bab 4.docx',
        r'E:\paper-4\research\draft\bab5_draft.md': r'E:\paper-4\research\draft\per_bab\Bab 5.docx'
    }
    
    for md, docx in files.items():
        with open(md, 'r', encoding='utf-8') as f:
            content = f.read()
        create_docx(template, docx, content)

if __name__ == "__main__":
    build_all()
    print("Done")
