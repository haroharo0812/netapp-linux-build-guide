# -*- coding: utf-8 -*-
import sys, os
from spire.doc import Document, ImageType
from spire.doc.common import *
src = sys.argv[1]; out = sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
os.makedirs(out, exist_ok=True)
doc = Document()
doc.LoadFromFile(src)
streams = doc.SaveImageToStreams(0, n, ImageType.Bitmap)
for i, st in enumerate(streams):
    p = os.path.join(out, f"page{i+1}.png")
    st.Save(p)
    print("saved", p)
doc.Close()
