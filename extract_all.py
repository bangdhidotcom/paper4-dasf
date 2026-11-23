import pdfplumber
import os

PAPERS_DIR = r"E:\paper-4\research\reference\papers"
OUTPUT_DIR = r"E:\paper-4\research\reference\papers_text"
os.makedirs(OUTPUT_DIR, exist_ok=True)

target_papers = {
    "DBR": "7_Yan_2008_DBR.pdf",
    "EEDBR": "12_Wahid_2011_EEDBR.pdf",
    "IDBR": "18_Farooq_2021_IDBR.pdf",
    "SDBR": "17_Wang_2018_Energy_Aware_Void_Avoidable.pdf",
    "DBR-SA": "19_Wadud_2021_EBER2.pdf",
    "PDBR": "15_Karimi_2022_FB_DBR.pdf",
    "QDBR": "16_Ye_Jiang_2024_Trust_Void_Avoided.pdf",
}

for proto, filename in target_papers.items():
    pdf_path = os.path.join(PAPERS_DIR, filename)
    output_path = os.path.join(OUTPUT_DIR, f"{proto}_fulltext.txt")
    
    if not os.path.exists(pdf_path):
        print("[SKIP] {} not found".format(filename))
        continue
    
    print("[EXTRACT] {} -> {}".format(proto, filename))
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            full_text = ""
            for i, page in enumerate(pdf.pages):
                t = page.extract_text()
                if t:
                    full_text += "\n--- PAGE {} ---\n".format(i+1) + t
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(full_text)
        
        print("  OK: {} chars written".format(len(full_text)))
    except Exception as e:
        print("  ERROR: {}".format(e))

print("\nAll done.")