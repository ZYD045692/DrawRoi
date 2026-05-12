"""测试空白文档能否打开"""
from docx import Document
doc = Document()
doc.add_paragraph('hello world')
doc.save('tmp/test_blank.docx')
print('Saved')
