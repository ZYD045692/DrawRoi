"""最简单的 OMML 测试：x"""
from docx import Document
from docx.oxml import parse_xml
import os

OMML_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
simple = f'<m:oMath xmlns:m="{OMML_NS}"><m:r><m:t>x</m:t></m:r></m:oMath>'

doc = Document()
p = doc.add_paragraph()
p._element.append(parse_xml(simple))
path = 'tmp/test_simple.docx'
doc.save(path)
print('Saved', path, os.path.getsize(path))
