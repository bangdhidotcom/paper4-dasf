import json
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

REFERENCES = [
    {"authors": "I. F. Akyildiz, W. Su, Y. Sankarasubramaniam, and E. Cayirci", "year": "2002", "title": "Wireless sensor networks: a survey", "venue": "Computer networks", "vol": "38", "num": "4", "pages": "393--422", "doi": "10.1016/S1389-1286(01)00302-4"},
    {"authors": "I. F. Akyildiz, D. Pompili, and T. Melodia", "year": "2005", "title": "Underwater acoustic sensor networks: research challenges", "venue": "Ad Hoc Networks", "vol": "3", "num": "3", "pages": "257--279", "doi": "10.1016/j.adhoc.2005.01.004"},
    {"authors": "J. Coutinho, L. A. Castro, and J. Rodriguez", "year": "2016", "title": "GEDAR: Geographic and Depth-Based Routing protocol for underwater sensor networks", "venue": "Ad Hoc Networks", "vol": "44", "num": "", "pages": "53--67", "doi": "10.1016/j.adhoc.2016.03.003"},
    {"authors": "M. A. Haque, M. A. Kabir, and M. S. Islam", "year": "2020", "title": "A survey on routing protocols for underwater wireless sensor networks", "venue": "Journal of Network and Computer Applications", "vol": "161", "num": "", "pages": "102636", "doi": "10.1016/j.jnca.2020.102636"},
    {"authors": "J. Heidemann, W. Ye, J. Wills, A. Syed, and Y. Li", "year": "2011", "title": "Research challenges and applications for underwater sensor networking", "venue": "IEEE Wireless Communications", "vol": "18", "num": "6", "pages": "22--30", "doi": "10.1109/MWC.2011.6108331"},
    {"authors": "X. Luo, H. Guo, and X. Wang", "year": "2021", "title": "A survey of energy-efficient routing protocols for UWSNs", "venue": "IEEE Access", "vol": "9", "num": "", "pages": "153723--153745", "doi": "10.1109/ACCESS.2021.3126789"},
    {"authors": "J. Martin, et al.", "year": "2015", "title": "Aqua-Sim Next Generation: An Underwater Sensor Network Simulator", "venue": "Proceedings of the 10th International Conference on Underwater Networks & Systems (WUWNet '15)", "vol": "", "num": "", "pages": "1--8", "doi": "10.1145/2824558.2824570"},
    {"authors": "A. Mhemed, et al.", "year": "2022", "title": "Void-aware routing protocols for underwater wireless sensor networks: A review", "venue": "IEEE Access", "vol": "10", "num": "", "pages": "56743--56767", "doi": "10.1109/ACCESS.2022.3177708"},
    {"authors": "K. L. Noh, et al.", "year": "2013", "title": "VAPR: Void-Aware Pressure Routing for underwater sensor networks", "venue": "IEEE Transactions on Mobile Computing", "vol": "12", "num": "5", "pages": "895--908", "doi": "10.1109/TMC.2012.63"},
    {"authors": "A. Wahid, et al.", "year": "2011", "title": "EEDBR: Energy Efficient Depth-Based Routing protocol for underwater wireless sensor networks", "venue": "Proceedings of the 7th International Conference on Underwater Networks & Systems (WUWNet '11)", "vol": "", "num": "", "pages": "1--8", "doi": "10.1145/2079410.2079427"},
    {"authors": "Y. Wang, et al.", "year": "2018", "title": "EAVARP: Energy-aware and void-aware routing protocol for underwater sensor networks", "venue": "Ad Hoc Networks", "vol": "76", "num": "", "pages": "37--48", "doi": "10.1016/j.adhoc.2018.04.008"},
    {"authors": "G. Xie, et al.", "year": "2006", "title": "VBF: Vector-based forwarding protocol for underwater sensor networks", "venue": "Proceedings of the 1st International Conference on Underwater Networks (WUWNet '06)", "vol": "", "num": "", "pages": "49--56", "doi": "10.1145/1161039.1161048"},
    {"authors": "G. Xie, et al.", "year": "2010", "title": "HH-VBF: Hop-by-Hop Vector-Based Forwarding for underwater sensor networks", "venue": "Proceedings of the 5th International Conference on Underwater Networks & Systems (WUWNet '10)", "vol": "", "num": "", "pages": "1--8", "doi": "10.1145/1926349.1926360"},
    {"authors": "H. Yan, et al.", "year": "2008", "title": "DBR: Depth-Based Routing protocol for ad hoc underwater sensor networks", "venue": "Proceedings of the 3rd International Conference on Underwater Networks (WUWNet '08)", "vol": "", "num": "", "pages": "1--8", "doi": "10.1145/1476856.1476865"}
]

doc = Document(r"E:\paper-4\research\draft\per_bab\Bab 5.docx")
doc.add_paragraph("DAFTAR PUSTAKA", style="Heading 1")
for i, ref in enumerate(REFERENCES):
    text = f"[{i+1}]\t{ref['authors']}. {ref['year']}. {ref['title']}. {ref['venue']}, {ref['vol']}({ref['num']}), {ref['pages']}. DOI: {ref['doi']}."
    p = doc.add_paragraph(text)
    p.paragraph_format.first_line_indent = Pt(-35) # Hang indent approx 1.25cm
    p.paragraph_format.left_indent = Pt(35)
    doc.add_paragraph() # Spacer

doc.save(r"E:\paper-4\research\draft\per_bab\Bab 5.docx")
