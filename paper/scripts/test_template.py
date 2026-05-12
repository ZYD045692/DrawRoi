"""使用 5.docx 模板测试 OMML"""
from docx import Document
from docx.oxml import OxmlElement

doc = Document('doc/5.docx')
# 清空默认内容
for p in doc.paragraphs:
    if p.text.strip() == '':
        p._element.getparent().remove(p._element)

p = doc.add_paragraph()
omml = OxmlElement('m:oMath')
r = OxmlElement('m:r')
t = OxmlElement('m:t')
t.text = 'x + y = z'
r.append(t)
omml.append(r)
p._element.append(omml)

doc.save('tmp/test_template.docx')
print('Saved')
