# -*- coding: utf-8 -*-
import sys, zipfile, re
import xml.etree.ElementTree as ET
from docx import Document

path = sys.argv[1]
z = zipfile.ZipFile(path)
for n in z.namelist():
    if n.endswith('.xml') or n.endswith('.rels'):
        try:
            ET.fromstring(z.read(n))
        except Exception as e:
            print('XML ERROR', n, e); sys.exit(1)
print('XML well-formed: OK (%d parts)' % len(z.namelist()))

doc = Document(path)
h = {1:0,2:0,3:0}
for p in doc.paragraphs:
    st = p.style.name
    if st.startswith('Heading '):
        lv = int(st.split()[1])
        if lv in h: h[lv]+=1
print('Headings H1/H2/H3 =', h[1], h[2], h[3])
print('Paragraphs:', len(doc.paragraphs))
print('Tables:', len(doc.tables))
chars = sum(len(p.text) for p in doc.paragraphs)
tchars = 0
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            tchars += len(c.text)
print('Body chars: %d, table chars: %d, total: %d' % (chars, tchars, chars+tchars))
print('Sections:', len(doc.sections))
d = z.read('word/document.xml').decode('utf8')
print('sectPr count:', d.count('<w:sectPr'))
print('TOC field:', 'TOC \o' in d)
print('updateFields:', b'updateFields' in z.read('word/settings.xml'))
# table width sanity
bad=0
for t in doc.tables:
    total = sum(int(gc.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}w')) for gc in t._tbl.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tblGrid'))
    if total > 9639: bad+=1; print('  WIDE TABLE', total)
print('Tables exceeding content width:', bad)
