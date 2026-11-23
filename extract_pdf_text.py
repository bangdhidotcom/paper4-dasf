import sys
import os

# Try pdfplumber
try:
    import pdfplumber
    print("pdfplumber available")
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False
    print("pdfplumber not available")

# Try fitz (PyMuPDF)
try:
    import fitz
    print("PyMuPDF available")
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False
    print("PyMuPDF not available")

PAPERS_DIR = r"E:\paper-4\research\reference\papers"
OUTPUT_DIR = r"E:\paper-4\research\reference\papers_text"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def extract_with_pdfplumber(pdf_path, output_path):
    try:
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n\n"
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
        return True, f"Extracted {len(text)} chars"
    except Exception as e:
        return False, str(e)

def extract_with_fitz(pdf_path, output_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text() + "\n\n"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        doc.close()
        return True, f"Extracted {len(text)} chars"
    except Exception as e:
        return False, str(e)

# Target papers for 7 comparison protocols
target_papers = {
    "DBR": "7_Yan_2008_DBR.pdf",
    "EEDBR": "12_Wahid_2011_EEDBR.pdf",
    "IDBR": "18_Farooq_2021_IDBR.pdf",
    "SDBR": "17_Wang_2018_Energy_Aware_Void_Avoidable.pdf",
    "DBR-SA": "19_Wadud_2021_EBER2.pdf",
    "PDBR": "15_Karimi_2022_FB_DBR.pdf",
    "QDBR": "16_Ye_Jiang_2024_Trust_Void_Avoided.pdf",
}

print(f"\n{'='*60}")
print("Extracting text from {} papers...".format(len(target_papers)))
print(f"{'='*60}\n")

for proto, filename in target_papers.items():
    pdf_path = os.path.join(PAPERS_DIR, filename)
    output_path = os.path.join(OUTPUT_DIR, f"{proto}_extracted.txt")
    
    if not os.path.exists(pdf_path):
        print(f"[{proto}] ❌ FILE NOT FOUND: {filename}")
        continue
    
    print(f"[{proto}] Processing {filename}...")
    
    success = False
    msg = ""
    
    if HAS_PDFPLUMBER:
        success, msg = extract_with_pdfplumber(pdf_path, output_path)
    elif HAS_FITZ:
        success, msg = extract_with_fitz(pdf_path, output_path)
    else:
        success, msg = False, "No PDF library available"
    
    if success:
        print(f"  [OK] {msg}")
        # Print first 500 chars as preview
        with open(output_path, 'r', encoding='utf-8') as f:
            preview = f.read(500)
        print(f"  Preview: {preview[:200]}...")
    else:
        print(f"  [FAIL] {msg}")

print("\nDone.")