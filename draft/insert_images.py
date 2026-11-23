# -*- coding: utf-8 -*-
"""Ganti media Gambar 1.1/1.2/2.1 di docx dengan gambar dari folder figures."""
import zipfile, shutil, os, hashlib

DOCX = r'E:\paper-4\research\draft\TA_DASF_Bab1_Bab2.docx'
TMP = DOCX + '.tmp'
NEW = r'E:\paper-4\research\draft\figures'

mapping = {
    'word/media/image2.png': os.path.join(NEW, 'fig1_1_arsitektur_uwsn.png'),
    'word/media/image3.png': os.path.join(NEW, 'fig1_2_masalah_void.png'),
    'word/media/image4.png': os.path.join(NEW, 'fig2_1_taksonomi_routing.png'),
}

z = zipfile.ZipFile(DOCX)
with zipfile.ZipFile(TMP, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in z.infolist():
        if item.filename in mapping:
            with open(mapping[item.filename], 'rb') as fh:
                data = fh.read()
            zout.writestr(item, data)
        else:
            zout.writestr(item, z.read(item.filename))
z.close()
shutil.move(TMP, DOCX)

# verifikasi
z = zipfile.ZipFile(DOCX)
for name in mapping:
    data = z.read(name)
    print('%-24s %8d bytes  md5=%s' % (name, len(data), hashlib.md5(data).hexdigest()[:10]))
print('sumber:')
for p in mapping.values():
    d = open(p, 'rb').read()
    print('  %-40s %8d bytes  md5=%s' % (os.path.basename(p), len(d), hashlib.md5(d).hexdigest()[:10]))
z.close()
print('OK')
