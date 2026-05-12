"""调试：单条 MathML 公式转 Word，确认 OMML 渲染效果。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils.convert_md_to_word import mathml_to_omml
from docx import Document

mathml_str = '''<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><mrow><mi>C</mi><mi>r</mi><mi>o</mi><mi>s</mi><mi>s</mi><mi>E</mi><mi>n</mi><mi>t</mi><mi>r</mi><mi>o</mi><mi>p</mi><mi>y</mi><mi>L</mi><mi>o</mi><mi>s</mi><mi>s</mi><mo>&#x0003D;</mo><mo>&#x02212;</mo><munderover><mo>&#x02211;</mo><mrow><mi>c</mi><mo>&#x0003D;</mo><mn>1</mn></mrow><mrow><mi>M</mi></mrow></munderover><msub><mi>y</mi><mrow><mi>o</mi><mo>&#x0002C;</mo><mi>c</mi></mrow></msub><mi>log</mi><mo stretchy="false">&#x00028;</mo><msub><mi>p</mi><mrow><mi>o</mi><mo>&#x0002C;</mo><mi>c</mi></mrow></msub><mo stretchy="false">&#x00029;</mo></mrow></math>'''

doc = Document()
p = doc.add_paragraph()
p._element.append(mathml_to_omml(mathml_str))
doc.save('test_formula.docx')
print('已生成 test_formula.docx')
