"""测试 OxmlElement 创建 OMML"""
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import os

doc = Document()
p = doc.add_paragraph()

# 用 OxmlElement 创建 oMath
omml = OxmlElement('m:oMath')
r = OxmlElement('m:r')
t = OxmlElement('m:t')
t.text = 'x'
r.append(t)
omml.append(r)
p._element.append(omml)

path = 'tmp/test_oxml.docx'
doc.save(path)
print('Saved', path, os.path.getsize(path))
