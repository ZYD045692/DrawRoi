#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将 1.md 的 Markdown 内容转换为 Word 文档格式，
并填充到复制的 "5.docx" 第 1 页模板中。

功能说明：
1. 复制源 Word 文档（.doc）的第 1 页作为模板；
2. 解析 Markdown 文件，按规则转换标题、正文、图片和注释；
3. 参考毕业设计说明书格式设置字体、行间距、对齐方式；
4. 生成新的 Word 文档（.docx 格式）。

运行方式（参考 uv.md）：
    uv run python convert_md_to_word.py

依赖包：
    - python-docx（用于创建 .docx 文档）
    - pywin32（用于读取旧版 .doc 文件，Windows 环境）
"""

import os
import re
import sys
import xml.etree.ElementTree as ET


# =============================================================================
# 常量配置：格式参考 "5.docx" 及 template.docx
# =============================================================================

# 字体名称
FONT_SONGTI = "宋体"
FONT_HEITI = "黑体"
FONT_TIMES = "Times New Roman"
FONT_CAMBRIA_MATH = "Cambria Math"

# 字号（单位：磅 pt）
SIZE_XIAOSI = 12      # 小四，正文默认 / 三级标题
SIZE_XIAOSAN = 15     # 小三，一级标题
SIZE_SIHAO = 14       # 四号，二级标题
SIZE_XIAOWU = 9       # 小五，页脚
SIZE_WUHAO = 10.5     # 五号，图表/图注

# 段落格式
LINE_SPACING_1_5 = 1.5          # 1.5 倍行距
FIRST_LINE_INDENT_PT = 24       # 首行缩进 2 字符 = 2 x 小四号12pt = 24pt
FIRST_LINE_INDENT_CM = 0.85     # 首行缩进（厘米）
# 段前段后 0.5 行 = 字号 x 1.5倍行距 x 0.5
SPACE_BEFORE_AFTER_H1_PT = 11.25  # 一级标题：小三号15pt x 1.5 x 0.5 = 11.25pt
SPACE_BEFORE_AFTER_H2_PT = 10.5   # 二级标题：四号14pt x 1.5 x 0.5 = 10.5pt
SPACE_BEFORE_AFTER_H3_PT = 9      # 三级标题：小四号12pt x 1.5 x 0.5 = 9pt

# 对齐方式（python-docx 枚举值）
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.shared import Pt, Cm, Inches
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml, OxmlElement
from docx.shared import RGBColor


# =============================================================================
# 通用辅助函数
# =============================================================================

def _set_run_font(run, font_name: str, font_size, east_asia: str = None,
                  bold: bool = None, italic: bool = None, underline=None):
    """设置 run 的字体属性。east_asia 默认与 font_name 相同。None 表示不设置。"""
    run.font.name = font_name
    run.font.size = font_size
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    run.font.color.rgb = None
    ea = east_asia or font_name
    rpr = run._element.get_or_add_rPr()
    if underline is not None:
        u_elem = OxmlElement('w:u')
        u_elem.set(qn('w:val'), 'single' if underline else 'none')
        rpr.append(u_elem)
    rpr.rFonts.set(qn('w:eastAsia'), ea)
    rpr.rFonts.set(qn('w:ascii'), font_name)
    rpr.rFonts.set(qn('w:hAnsi'), font_name)


def _add_space_run(paragraph, count: int = 1, font_name: str = None, font_size = None) -> None:
    """在段落中添加 count 个空格，可指定字体和字号。默认宋体小四。"""
    fn = font_name or FONT_SONGTI
    fs = font_size or Pt(SIZE_XIAOSI)
    _set_run_font(paragraph.add_run(" " * count), fn, fs)


def _end_section(doc, start_type) -> None:
    """在最后一个段落的 pPr 上附加分节符，避免 add_section 产生空行。"""
    from copy import deepcopy
    from docx.oxml.ns import qn
    body = doc._element.body
    old_sectPr = body.find(qn('w:sectPr'))
    if old_sectPr is None:
        return
    body.remove(old_sectPr)
    break_sectPr = deepcopy(old_sectPr)
    for child in list(break_sectPr):
        if child.tag == qn('w:type'):
            break_sectPr.remove(child)
    type_elem = OxmlElement('w:type')
    type_map = {WD_SECTION_START.NEW_PAGE: 'nextPage', WD_SECTION_START.NEW_COLUMN: 'nextColumn',
                WD_SECTION_START.CONTINUOUS: 'continuous', WD_SECTION_START.EVEN_PAGE: 'evenPage',
                WD_SECTION_START.ODD_PAGE: 'oddPage'}
    type_elem.set(qn('w:val'), type_map.get(start_type, 'nextPage'))
    break_sectPr.append(type_elem)
    last_p = body.findall(qn('w:p'))[-1]
    pPr = last_p.find(qn('w:pPr'))
    if pPr is None:
        pPr = OxmlElement('w:pPr')
        last_p.insert(0, pPr)
    pPr.append(break_sectPr)
    body.append(old_sectPr)


def _insert_blank_lines(doc, count: int, line_spacing=LINE_SPACING_1_5,
                        page_break_first: bool = False):
    """插入空白行（带显式段间距和空格 run）。page_break_first=True 时第一页带分页符。"""
    for i in range(count):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = line_spacing
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if page_break_first and i == 0:
            p.paragraph_format.page_break_before = True
        run = p.add_run(" ")
        run.font.size = Pt(SIZE_XIAOSI)


def _insert_section_title(doc, text: str, alignment=WD_ALIGN_PARAGRAPH.CENTER,
                          outline_level: str = '0', bold: bool = False):
    """插入分节标题（小三黑体），返回段落对象。"""
    p = doc.add_paragraph()
    p.alignment = alignment
    p.paragraph_format.line_spacing = LINE_SPACING_1_5
    p.paragraph_format.first_line_indent = None
    if outline_level is not None:
        pPr = p._element.get_or_add_pPr()
        _set_outline_level(pPr, outline_level)
    _set_run_font(p.add_run(text), FONT_HEITI, Pt(SIZE_XIAOSAN), bold=bold)
    return p


def _add_inline_math_paragraph(paragraph, text: str):
    """拆分文本中的行内 <math> 公式并追加到段落。"""
    parts = re.split(r'(<math[^>]*>.*?</math>)', text)
    for part in parts:
        if part.startswith('<math'):
            try:
                _add_omml_to_paragraph(paragraph, mathml_to_omml(part))
            except Exception:
                formula_text = re.sub(r'<[^>]+>', '', part).strip()
                _add_body_run(paragraph, formula_text, is_formula=True)
        else:
            _add_body_run(paragraph, part, is_formula=False)


# =============================================================================
# MathML → OMML 转换（Word 可识别为原生公式）
# =============================================================================

OMML_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'


def _xml_escape(text: str) -> str:
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _omml_run(text: str) -> str:
    return f'<m:r><m:t>{_xml_escape(text)}</m:t></m:r>'


def _mml_tag(elem) -> str:
    tag = elem.tag
    return tag.split('}', 1)[-1] if '}' in tag else tag


def _mml_to_omml_str(elem) -> str:
    """递归将 MathML 元素转为 OMML XML 字符串。"""
    tag = _mml_tag(elem)
    text = (elem.text or '').strip()

    if tag == 'math':
        # 根元素，处理所有子节点
        result = ''
        if text:
            result += _omml_run(text)
        for child in elem:
            result += _mml_to_omml_str(child)
        return result

    if tag in ('mi', 'mn', 'mo'):
        result = _omml_run(text)
        for child in elem:
            result += _mml_to_omml_str(child)
        tail = (elem.tail or '').strip()
        if tail:
            result += _omml_run(tail)
        return result

    if tag == 'mrow':
        result = ''
        if text:
            result += _omml_run(text)
        for child in elem:
            result += _mml_to_omml_str(child)
        return result

    if tag == 'msub':
        children = list(elem)
        base = _mml_to_omml_str(children[0]) if children else ''
        sub = _mml_to_omml_str(children[1]) if len(children) > 1 else ''
        return f'<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>'

    if tag == 'msup':
        children = list(elem)
        base = _mml_to_omml_str(children[0]) if children else ''
        sup = _mml_to_omml_str(children[1]) if len(children) > 1 else ''
        return f'<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>'

    if tag == 'msubsup':
        children = list(elem)
        base = _mml_to_omml_str(children[0]) if children else ''
        sub = _mml_to_omml_str(children[1]) if len(children) > 1 else ''
        sup = _mml_to_omml_str(children[2]) if len(children) > 2 else ''
        return f'<m:sSubSup><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>'

    if tag == 'mover':
        children = list(elem)
        base = _mml_to_omml_str(children[0]) if children else ''
        # 提取重音字符
        acc_char = ''
        if len(children) > 1:
            acc_text = (children[1].text or '').strip()
            if acc_text == '^':
                acc_char = '&#x302;'
            elif acc_text == '~':
                acc_char = '&#x303;'
            elif acc_text == '→':
                acc_char = '&#x20D7;'
            else:
                acc_char = _xml_escape(acc_text)
        return f'<m:acc><m:accPr><m:chr m:val="{acc_char}"/></m:accPr><m:e>{base}</m:e></m:acc>'

    if tag == 'munder':
        children = list(elem)
        base = _mml_to_omml_str(children[0]) if children else ''
        und = _mml_to_omml_str(children[1]) if len(children) > 1 else ''
        return f'<m:limLow><m:e>{base}</m:e><m:lim>{und}</m:lim></m:limLow>'

    if tag == 'munderover':
        children = list(elem)
        op_text = (children[0].text or '').strip() if children else ''
        und = _mml_to_omml_str(children[1]) if len(children) > 1 else ''
        ovr = _mml_to_omml_str(children[2]) if len(children) > 2 else ''
        if op_text in ('∑', '∏', '∫', '⋃', '⋂'):
            return (f'<m:nary><m:naryPr><m:chr m:val="{_xml_escape(op_text)}"/>'
                    f'<m:grow m:val="1"/></m:naryPr>'
                    f'<m:sub>{und}</m:sub><m:sup>{ovr}</m:sup>'
                    f'<m:e/></m:nary>')
        else:
            return f'<m:limUpp><m:e>{_mml_to_omml_str(children[0])}</m:e><m:sup>{ovr}</m:sup></m:limUpp>'

    if tag == 'mfrac':
        children = list(elem)
        num = _mml_to_omml_str(children[0]) if children else ''
        den = _mml_to_omml_str(children[1]) if len(children) > 1 else ''
        return f'<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>'

    if tag == 'msqrt':
        children = list(elem)
        inner = _mml_to_omml_str(children[0]) if children else ''
        return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:e>{inner}</m:e></m:rad>'

    # 未知元素按文本处理
    result = _omml_run(text) if text else ''
    for child in elem:
        result += _mml_to_omml_str(child)
    return result


def mathml_to_omml(mathml_str: str, half_pt: int = None) -> 'OxmlElement':
    """将 MathML 字符串转为 Word 可识别的 OMML 公式元素，含字号 defRPr。"""
    mathml_str = mathml_str.strip()
    root = ET.fromstring(mathml_str)
    inner = _mml_to_omml_str(root)
    hp = half_pt or int(SIZE_XIAOSI * 2)
    omml_xml = (f'<m:oMath xmlns:m="{OMML_NS}">'
                f'<m:defRPr><m:sz m:val="{hp}"/><m:szCs m:val="{hp}"/>'
                f'<m:italc m:val="0"/></m:defRPr>'
                f'{inner}</m:oMath>')
    return parse_xml(omml_xml)


def _add_omml_to_paragraph(paragraph, omml_element, font_size=None) -> None:
    """将 OMML 包在 w:r run 中追加到段落，设 Cambria Math + 字号。默认小四。"""
    fs = font_size or Pt(SIZE_XIAOSI)
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    iEl = OxmlElement('w:i')
    rPr.append(iEl)
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), FONT_CAMBRIA_MATH)
    rFonts.set(qn('w:hAnsi'), FONT_CAMBRIA_MATH)
    rPr.append(rFonts)
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), str(int(fs.pt * 2)))
    rPr.append(sz)
    szCs = OxmlElement('w:szCs')
    szCs.set(qn('w:val'), str(int(fs.pt * 2)))
    rPr.append(szCs)
    r.append(rPr)
    r.append(omml_element)
    paragraph._element.append(r)


# =============================================================================
# 解析 Markdown 文件
# =============================================================================

def parse_markdown(md_path: str) -> list:
    """
    解析 Markdown 文件，返回结构化内容列表。

    每个元素为字典，包含以下类型：
        - h1: 一级标题
        - h2: 二级标题
        - h3: 三级标题
        - paragraph: 正文段落
        - image: 图片（alt 作为图注）
        - quote: 引用/注释
        - display_math: 块级公式（$$...$$）
        - table: 表格（含可选的 caption）

    参数:
        md_path: Markdown 文件路径

    返回:
        结构化内容列表
    """
    content_list = []
    with open(md_path, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        raw_line = lines[i]
        line = raw_line.rstrip("\n")
        stripped = line.strip()

        if not stripped:
            content_list.append({"type": "empty", "text": ""})
            i += 1
            continue

        # 块级公式 <math ... display="block">...</math>（可能跨多行）
        if stripped.startswith("<math") and 'display="block"' in stripped:
            if not stripped.endswith("</math>"):
                # 多行 MathML
                math_parts = [stripped]
                i += 1
                while i < len(lines):
                    current = lines[i].rstrip("\n").strip()
                    math_parts.append(current)
                    i += 1
                    if current.endswith("</math>"):
                        break
                mathml = " ".join(math_parts)
            else:
                mathml = stripped
                i += 1
            formula_text = re.sub(r'<[^>]+>', '', mathml).strip()
            content_list.append({"type": "display_math", "text": formula_text, "mathml": mathml})
            continue

        # 块级公式 $$...$$（兼容旧格式）
        if stripped == "$$":
            i += 1
            formula_lines = []
            while i < len(lines):
                current = lines[i].rstrip("\n").strip()
                if current == "$$":
                    i += 1
                    break
                formula_lines.append(current)
                i += 1
            formula_text = " ".join(formula_lines)
            content_list.append({"type": "display_math", "text": formula_text})
            continue

        # 三级标题 ###
        if stripped.startswith("### "):
            content_list.append({"type": "h3", "text": stripped[4:]})
            i += 1
            continue

        # 二级标题 ##
        if stripped.startswith("## "):
            content_list.append({"type": "h2", "text": stripped[3:]})
            i += 1
            continue

        # 一级标题 #
        if stripped.startswith("# "):
            content_list.append({"type": "h1", "text": stripped[2:]})
            i += 1
            continue

        # 图片 ![alt](path)
        img_match = re.match(r"!\[(.*?)\]\((.*?)\)", stripped)
        if img_match:
            alt_text = img_match.group(1)
            img_path = img_match.group(2)
            content_list.append({
                "type": "image",
                "alt": alt_text,
                "path": img_path,
            })
            i += 1
            continue

        # 引用/注释 >
        if stripped.startswith("> "):
            content_list.append({"type": "quote", "text": stripped[2:]})
            i += 1
            continue

        # 表注：非空行 + 下一行是 | 表格
        if stripped and not stripped.startswith("|") and i + 1 < len(lines):
            next_line = lines[i + 1].rstrip("\n").strip()
            if next_line.startswith("|"):
                caption = stripped
                i += 1
                table_lines = []
                while i < len(lines):
                    current = lines[i].rstrip("\n").strip()
                    if current.startswith("|"):
                        table_lines.append(current)
                        i += 1
                    else:
                        break
                table_data = parse_table(table_lines)
                if table_data:
                    table_data["caption"] = caption
                    content_list.append({"type": "table", "data": table_data})
                continue

        # 表格 |...|
        if stripped.startswith("|"):
            table_lines = [stripped]
            i += 1
            while i < len(lines):
                current = lines[i].rstrip("\n").strip()
                if current.startswith("|"):
                    table_lines.append(current)
                    i += 1
                else:
                    break
            table_data = parse_table(table_lines)
            if table_data:
                content_list.append({"type": "table", "data": table_data})
            continue

        # 普通正文段落（可能包含行内公式 $...$）
        content_list.append({"type": "paragraph", "text": stripped})
        i += 1

    return content_list


def parse_table(table_lines: list) -> dict:
    """
    解析 Markdown 表格行，返回包含 headers 和 rows 的字典。
    """
    rows = []
    for line in table_lines:
        stripped = line.strip()
        # 去掉首尾的 |
        if stripped.startswith("|"):
            stripped = stripped[1:]
        if stripped.endswith("|"):
            stripped = stripped[:-1]
        cells = [cell.strip() for cell in stripped.split("|")]
        rows.append(cells)

    if len(rows) < 2:
        return None

    headers = rows[0]
    # 第二行为对齐分隔行，忽略；后续为数据行
    data_rows = rows[2:] if len(rows) > 2 else []
    return {"headers": headers, "rows": data_rows}


# =============================================================================
# 复制 .doc 前 N 页到新 .docx
# =============================================================================

def copy_doc_first_n_pages(src_doc_path: str, dst_docx_path: str, num_pages: int = 1,
                           word=None) -> bool:
    """
    复制 .doc 文件的前 num_pages 页内容，并另存为 .docx 格式。

    实现逻辑：
        1. 用 Word COM 打开源文档；
        2. 删除第 num_pages+1 页之后的所有内容；
        3. 另存为 .docx 格式到新路径。

    参数:
        src_doc_path: 源 .doc 文件路径
        dst_docx_path: 目标 .docx 文件路径
        num_pages: 要复制的页数
        word: 外部 Word 实例（复用时可传入），为 None 时自动创建

    返回:
        操作是否成功
    """
    own_word = False
    if word is None:
        try:
            import win32com.client
        except ImportError:
            print("[错误] 缺少 pywin32，无法在 Windows 上操作旧版 .doc 文件。")
            print("[建议] 请执行: uv add pywin32")
            return False
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        own_word = True

    success = False
    try:
        abs_src = os.path.abspath(src_doc_path)
        abs_dst = os.path.abspath(dst_docx_path)

        doc = word.Documents.Open(abs_src)
        total_pages = doc.ComputeStatistics(2)  # wdStatisticPages = 2
        print(f"[信息] 源文档总页数: {total_pages}")

        if total_pages > num_pages:
            selection = word.Selection
            selection.GoTo(1, 1, num_pages + 1)  # 跳到第 num_pages+1 页开头
            split_pos = selection.Start

            if split_pos < doc.Content.End:
                tail = doc.Range(split_pos, doc.Content.End)
                tail.Delete()
                print(f"[信息] 已删除第 {num_pages + 1} 页之后的内容。")

        # 另存为 .docx (FileFormat=12 对应 wdFormatXMLDocument)
        doc.SaveAs2(abs_dst, FileFormat=12)
        doc.Close()
        print(f"[成功] 前 {num_pages} 页模板已保存至: {abs_dst}")
        success = True

    except Exception as e:
        print(f"[错误] 复制前 {num_pages} 页时发生异常: {e}")
    finally:
        if own_word:
            word.Quit()

    return success


# =============================================================================
# python-docx 填充 Markdown 内容并设置格式
# =============================================================================

# 段前段后 0.5 行（Word 原生行单位，1行=100，0.5行=50）
SPACE_LINES_HALF = '50'


def _set_paragraph_spacing_lines(pPr, before_lines: str = None, after_lines: str = None,
                                   line_spacing = None, line_rule = None):
    """
    使用 Word 原生行单位（lines）设置段落间距，确保在 Word 中显示为"0.5行"等。
    同时清除磅值间距（before/after），避免冲突。
    """
    spacing = pPr.get_or_add_spacing()
    # 清除磅值间距
    if qn('w:before') in spacing.attrib:
        del spacing.attrib[qn('w:before')]
    if qn('w:after') in spacing.attrib:
        del spacing.attrib[qn('w:after')]
    # 设置行单位间距
    if before_lines is not None:
        spacing.set(qn('w:beforeLines'), before_lines)
    if after_lines is not None:
        spacing.set(qn('w:afterLines'), after_lines)
    if line_spacing is not None:
        spacing.set(qn('w:line'), line_spacing)
    if line_rule is not None:
        spacing.set(qn('w:lineRule'), line_rule)


def _set_outline_level(pPr, level: str):
    """设置段落大纲级别：0=一级标题, 1=二级标题, 2=三级标题"""
    outlineLvl = pPr.find(qn('w:outlineLvl'))
    if outlineLvl is None:
        outlineLvl = OxmlElement('w:outlineLvl')
        pPr.append(outlineLvl)
    outlineLvl.set(qn('w:val'), level)


def _add_heading_with_spaces(paragraph, text: str, font_name: str, font_size, bold: bool = None):
    """添加标题文本，空格部分使用宋体小四，标题文字使用指定字体。"""
    parts = re.split(r'(\s+)', text)
    for part in parts:
        if part.isspace():
            _set_run_font(paragraph.add_run(part), FONT_SONGTI, Pt(SIZE_XIAOSI))
        elif part:
            _set_run_font(paragraph.add_run(part), FONT_TIMES, font_size, east_asia=font_name, bold=bold)


def format_heading1(paragraph, text: str) -> None:
    """一级标题：小3号黑体，加粗，段前段后0.5行，1.5倍行距。"""
    _add_heading_with_spaces(paragraph, text, FONT_HEITI, Pt(SIZE_XIAOSAN), bold=True)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = LINE_SPACING_1_5
    paragraph.paragraph_format.first_line_indent = None
    pPr = paragraph._element.get_or_add_pPr()
    _set_paragraph_spacing_lines(pPr, before_lines=SPACE_LINES_HALF, after_lines=SPACE_LINES_HALF)
    _set_outline_level(pPr, '0')


def format_heading2(paragraph, text: str) -> None:
    """二级标题：4号黑体，加粗，段前段后0行，1.5倍行距。"""
    _add_heading_with_spaces(paragraph, text, FONT_HEITI, Pt(SIZE_SIHAO), bold=True)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = LINE_SPACING_1_5
    paragraph.paragraph_format.first_line_indent = None
    pPr = paragraph._element.get_or_add_pPr()
    _set_paragraph_spacing_lines(pPr, before_lines='0', after_lines='0')
    _set_outline_level(pPr, '1')


def format_heading3(paragraph, text: str) -> None:
    """三级标题：小4号黑体，不加粗，段前段后0行，1.5倍行距。"""
    _add_heading_with_spaces(paragraph, text, FONT_HEITI, Pt(SIZE_XIAOSI), bold=False)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = LINE_SPACING_1_5
    paragraph.paragraph_format.first_line_indent = None
    pPr = paragraph._element.get_or_add_pPr()
    _set_paragraph_spacing_lines(pPr, before_lines='0', after_lines='0')
    _set_outline_level(pPr, '2')


def _add_citation_hyperlink(paragraph, text: str, target: str) -> None:
    """添加引用上标超链接，如 [1] → _Ref1，取消下划线红色。"""
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('w:anchor'), target)
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    for tag, val in [('w:ascii', FONT_TIMES), ('w:hAnsi', FONT_TIMES)]:
        el = OxmlElement('w:rFonts')
        el.set(qn(tag), val)
        rPr.append(el)
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), str(int(SIZE_XIAOSI * 2)))
    rPr.append(sz)
    va = OxmlElement('w:vertAlign')
    va.set(qn('w:val'), 'superscript')
    rPr.append(va)
    color = OxmlElement('w:color')
    color.set(qn('w:val'), 'auto')
    rPr.append(color)
    u = OxmlElement('w:u')
    u.set(qn('w:val'), 'none')
    rPr.append(u)
    r.append(rPr)
    t = OxmlElement('w:t')
    t.text = text
    r.append(t)
    hyperlink.append(r)
    paragraph._element.append(hyperlink)


def _add_body_run(paragraph, text: str, is_formula: bool = False) -> None:
    """在段落中添加正文或公式 run，[n] 引用转上标超链接。"""
    if is_formula:
        _set_run_font(paragraph.add_run(text), FONT_CAMBRIA_MATH, Pt(SIZE_XIAOSI), italic=False)
        return
    parts = re.split(r'(\[\d+(?:[-,]\d+)*\])', text)
    for part in parts:
        if not part:
            continue
        if re.match(r'^\[\d+(?:[-,]\d+)*\]$', part):
            nums = re.findall(r'\d+', part)
            if nums:
                _add_citation_hyperlink(paragraph, part, f"_Ref{nums[0]}")
            else:
                _set_run_font(paragraph.add_run(part), FONT_TIMES, Pt(SIZE_XIAOSI), east_asia=FONT_SONGTI)
        else:
            _set_run_font(paragraph.add_run(part), FONT_TIMES, Pt(SIZE_XIAOSI), east_asia=FONT_SONGTI)


def format_body(paragraph, text: str) -> None:
    """正文：小4号宋体+TNR，两端对齐，首行缩进2字符，1.5倍行距。"""
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.line_spacing = LINE_SPACING_1_5
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)

    pPr = paragraph._element.get_or_add_pPr()
    ind = pPr.get_or_add_ind()
    ind.set(qn('w:firstLineChars'), '200')
    if qn('w:firstLine') in ind.attrib:
        del ind.attrib[qn('w:firstLine')]

    _add_inline_math_paragraph(paragraph, text)


def format_image_caption(paragraph, text: str) -> None:
    """图片图注/表注：5号宋体，居中，行距1.5倍。"""
    _set_run_font(paragraph.add_run(text), FONT_TIMES, Pt(SIZE_WUHAO), east_asia=FONT_SONGTI)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.line_spacing = LINE_SPACING_1_5
    paragraph.paragraph_format.first_line_indent = None
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)


format_table_caption = format_image_caption


def format_display_math(paragraph, text: str = "", mathml: str = "", eq_number: str = None) -> None:
    """块级公式：优先 MathML→OMML，否则 Cambria Math 斜体。eq_number 时右顶格排。"""
    if eq_number:
        pPr = paragraph._element.get_or_add_pPr()
        tabs_elem = OxmlElement('w:tabs')
        center_tab = OxmlElement('w:tab')
        center_tab.set(qn('w:val'), 'center')
        center_tab.set(qn('w:pos'), '4536')
        tabs_elem.append(center_tab)
        right_tab = OxmlElement('w:tab')
        right_tab.set(qn('w:val'), 'right')
        right_tab.set(qn('w:pos'), '9072')
        tabs_elem.append(right_tab)
        pPr.append(tabs_elem)
        paragraph.add_run('\t')

    if mathml:
        try:
            _add_omml_to_paragraph(paragraph, mathml_to_omml(mathml))
        except Exception:
            _set_run_font(paragraph.add_run(text), FONT_CAMBRIA_MATH, Pt(SIZE_XIAOSI), italic=False)
    else:
        _set_run_font(paragraph.add_run(text), FONT_CAMBRIA_MATH, Pt(SIZE_XIAOSI), italic=False)

    if eq_number:
        paragraph.add_run('\t')
        _set_run_font(paragraph.add_run(eq_number), FONT_CAMBRIA_MATH, Pt(SIZE_XIAOSI))

    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if not eq_number else WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = LINE_SPACING_1_5
    paragraph.paragraph_format.first_line_indent = None
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)


def format_quote(paragraph, text: str) -> None:
    """引用/注释：小4号宋体+TNR，两端对齐，首行缩进2字符。"""
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.line_spacing = LINE_SPACING_1_5
    paragraph.paragraph_format.first_line_indent = Cm(FIRST_LINE_INDENT_CM)
    _add_inline_math_paragraph(paragraph, text)


def add_three_line_table(doc, table_data: dict) -> None:
    """
    在文档中插入三线表。
    三线表格式：仅保留顶线、表头底线和表格底线，无竖线；表头加粗；五号字体。
    """
    headers = table_data.get("headers", [])
    rows = table_data.get("rows", [])
    if not headers:
        return

    num_cols = len(headers)
    num_rows = 1 + len(rows)
    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 设置表格整体边框（顶线、底线，无竖线无内部线）
    tbl = table._tbl
    tblPr = tbl.tblPr
    if tblPr is None:
        tblPr = parse_xml(f'<w:tblPr {nsdecls("w")}/>')
        tbl.append(tblPr)

    existing_borders = tblPr.find(qn('w:tblBorders'))
    if existing_borders is not None:
        tblPr.remove(existing_borders)

    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '  <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '  <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    tblPr.append(tblBorders)

    def _set_cell_text(cell, text: str, bold: bool = False):
        """设置单元格文本，支持行内 <math> 公式，水平+垂直居中。"""
        cell.text = ''
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p.paragraph_format.line_spacing = LINE_SPACING_1_5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

        parts = re.split(r'(<math[^>]*>.*?</math>)', text)
        for part in parts:
            if part.startswith('<math'):
                try:
                    _add_omml_to_paragraph(p, mathml_to_omml(part, int(SIZE_WUHAO * 2)), Pt(SIZE_WUHAO))
                except Exception:
                    formula_text = re.sub(r'<[^>]+>', '', part).strip()
                    _set_run_font(p.add_run(formula_text), FONT_CAMBRIA_MATH,
                                  Pt(SIZE_WUHAO), bold=bold, italic=False)
            else:
                _set_run_font(p.add_run(part), FONT_TIMES, Pt(SIZE_WUHAO),
                              east_asia=FONT_SONGTI, bold=bold)

    # 填充表头
    header_row = table.rows[0]
    for i, header in enumerate(headers):
        if i >= num_cols:
            break
        cell = header_row.cells[i]
        _set_cell_text(cell, header, bold=False)
        # 给表头单元格加底部边框（三线表的第二条线）
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            '  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
            '</w:tcBorders>'
        )
        tcPr.append(tcBorders)

    # 表头跨页重复
    for cell in header_row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcHeader = OxmlElement('w:tblHeader')
        tcPr.append(tcHeader)

    # 填充数据行
    for row_idx, row_data in enumerate(rows):
        row = table.rows[row_idx + 1]
        for col_idx, cell_text in enumerate(row_data):
            if col_idx >= num_cols:
                break
            cell = row.cells[col_idx]
            _set_cell_text(cell, cell_text, bold=False)



def _add_svg(doc, svg_path: str, width_inches: float = 5.5) -> None:
    """SVG 直接嵌入 Word，从 viewBox 读取宽高比计算高度。"""
    import uuid
    from docx.opc.part import Part
    from docx.opc.packuri import PackURI

    with open(svg_path, 'rb') as f:
        svg_bytes = f.read()

    # 从 SVG 提取 viewBox 宽高比
    svg_text = svg_bytes.decode('utf-8')
    vb_match = re.search(r'viewBox=["\']([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)[\'"]', svg_text)
    if vb_match:
        svg_w, svg_h = float(vb_match.group(3)), float(vb_match.group(4))
        ratio = svg_h / svg_w
    else:
        ratio = 0.6  # fallback

    svg_name = os.path.basename(svg_path)
    part_name = f'/word/media/{uuid.uuid4().hex[:8]}_{svg_name}'
    svg_part = Part(PackURI(part_name), 'image/svg+xml', svg_bytes, doc.part.package)
    svg_rId = doc.part.relate_to(svg_part, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')

    cx = int(width_inches * 914400)
    cy = int(width_inches * ratio * 914400)

    drawing_xml = (
        f'<w:drawing xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        f' xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"'
        f' xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
        f' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'  <wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'    <wp:extent cx="{cx}" cy="{cy}"/>'
        f'    <wp:docPr id="1" name="{svg_name}"/>'
        f'    <a:graphic>'
        f'      <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'        <pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'          <pic:nvPicPr>'
        f'            <pic:cNvPr id="0" name="{svg_name}"/>'
        f'            <pic:cNvPicPr/>'
        f'          </pic:nvPicPr>'
        f'          <pic:blipFill>'
        f'            <a:blip r:embed="{svg_rId}"/>'
        f'            <a:stretch><a:fillRect/></a:stretch>'
        f'          </pic:blipFill>'
        f'          <pic:spPr>'
        f'            <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'            <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'          </pic:spPr>'
        f'        </pic:pic>'
        f'      </a:graphicData>'
        f'    </a:graphic>'
        f'  </wp:inline>'
        f'</w:drawing>'
    )

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    run_elem = OxmlElement('w:r')
    run_elem.append(parse_xml(drawing_xml))
    p._element.append(run_elem)


def add_image_to_doc(doc, img_path: str, alt_text: str, base_dir: str, fig_number: str = None) -> None:
    """插入图片并添加图注（fig_number 如 "图2.1"）。"""
    if not os.path.isabs(img_path):
        img_path = os.path.join(base_dir, img_path)
    img_path = os.path.abspath(img_path)

    if not os.path.exists(img_path):
        print(f"[警告] 图片不存在，已跳过: {img_path}")
        p = doc.add_paragraph()
        run = p.add_run(f"[图片缺失: {alt_text}]")
        run.font.color.rgb = RGBColor(0xFF, 0x00, 0x00)
        return

    # Collect image info for report
    if os.path.exists(img_path):
        fname = os.path.basename(img_path)
        fsize = round(os.path.getsize(img_path) / 1024, 1)
        _image_report.append((fname, fsize, img_path))

    if img_path.lower().endswith('.svg'):
        _add_svg(doc, img_path, width_inches=5.5)
    else:
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run()
        run.add_picture(img_path, width=Inches(5.5))

    caption_text = f"{fig_number}  {alt_text}" if fig_number else alt_text
    format_image_caption(doc.add_paragraph(), caption_text)


def insert_abstract_page_zh(doc, md_path: str) -> None:
    """中文摘要页：空2行 → "摘  要" → 空1行 → 正文 → 空2行 → 关键词。"""
    body_lines = []
    keywords = ""
    in_body = False
    in_keywords = False

    if not os.path.exists(md_path):
        print(f"[警告] 摘要文件不存在: {md_path}")
        return

    with open(md_path, "r", encoding="utf-8-sig") as f:
        for line in f:
            stripped = line.strip()
            if stripped.startswith("# "):
                in_body = False
                in_keywords = False
            elif stripped.startswith("关键词"):
                in_body = False
                in_keywords = True
                keywords = stripped
            elif in_keywords:
                keywords += stripped
            elif stripped and not in_body and not in_keywords:
                in_body = True
                body_lines.append(stripped)
            elif in_body and stripped:
                body_lines.append(stripped)

    body_text = "".join(body_lines)

    _insert_blank_lines(doc, 2)
    _insert_section_title(doc, "摘  要", bold=False)
    doc.add_paragraph()

    # 正文：小4号宋体，首行缩进 2 字符
    p_body = doc.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_body.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_body.paragraph_format.space_before = Pt(0)
    p_body.paragraph_format.space_after = Pt(0)
    pPr = p_body._element.get_or_add_pPr()
    ind = pPr.get_or_add_ind()
    ind.set(qn('w:firstLineChars'), '200')
    if qn('w:firstLine') in ind.attrib:
        del ind.attrib[qn('w:firstLine')]
    _set_run_font(p_body.add_run(body_text), FONT_TIMES, Pt(SIZE_XIAOSI), east_asia=FONT_SONGTI)

    doc.add_paragraph()
    doc.add_paragraph()

    # 关键词
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_kw.paragraph_format.first_line_indent = None
    _set_run_font(p_kw.add_run("关键词："), FONT_HEITI, Pt(SIZE_XIAOSI), bold=False)
    kw_content = keywords[4:] if keywords.startswith("关键词：") else keywords
    _set_run_font(p_kw.add_run(kw_content), FONT_TIMES, Pt(SIZE_XIAOSI), east_asia=FONT_SONGTI)


def insert_abstract_page_en(doc, md_path: str) -> None:
    """英文摘要页：Title → Abstract 正文 → Keywords。"""
    title = ""
    abstract_lines = []
    keywords = []
    in_abstract = False
    in_keywords = False

    if not os.path.exists(md_path):
        print(f"[警告] 摘要文件不存在: {md_path}")
        return

    with open(md_path, "r", encoding="utf-8-sig") as f:
        for line in f:
            stripped = line.strip()
            if re.match(r'^#{1,2}\s+Abstract', stripped):
                in_abstract = True
                in_keywords = False
            elif re.match(r'^#\s+Keywords\s*$', stripped):
                in_abstract = False
                in_keywords = True
            elif in_keywords and stripped.startswith("# "):
                keywords.append(stripped[2:].strip())
            elif stripped.startswith("# ") and not stripped.startswith("## "):
                title = stripped[2:]
                in_abstract = False
                in_keywords = False
            elif in_abstract and stripped:
                abstract_lines.append(stripped)

    body_text = " ".join(abstract_lines)

    _insert_blank_lines(doc, 2, page_break_first=True)

    # Title 行：左对齐，"Title" 加粗，题目下划线
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_title.paragraph_format.first_line_indent = None
    _set_run_font(p_title.add_run("Title  "), FONT_TIMES, Pt(SIZE_XIAOSAN), bold=True, underline=False)
    _set_run_font(p_title.add_run(title), FONT_TIMES, Pt(SIZE_XIAOSAN), bold=False, underline=True)

    doc.add_paragraph()

    # Abstract 标题
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_abs.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_abs.paragraph_format.first_line_indent = None
    pPr = p_abs._element.get_or_add_pPr()
    _set_outline_level(pPr, '0')
    _set_run_font(p_abs.add_run("Abstract"), FONT_TIMES, Pt(SIZE_XIAOSAN), bold=True)

    # Abstract 正文
    p_body = doc.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_body.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_body.paragraph_format.first_line_indent = None
    _set_run_font(p_body.add_run(body_text), FONT_TIMES, Pt(SIZE_XIAOSI))

    doc.add_paragraph()
    doc.add_paragraph()

    # Keywords
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_kw.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_kw.paragraph_format.first_line_indent = None
    _set_run_font(p_kw.add_run("Keywords  "), FONT_TIMES, Pt(SIZE_XIAOSI), bold=True)
    for i, kw in enumerate(keywords):
        _set_run_font(p_kw.add_run(kw), FONT_TIMES, Pt(SIZE_XIAOSI))
        if i < len(keywords) - 1:
            _add_space_run(p_kw, 2)



def insert_toc_page(doc) -> None:
    """插入目录页：空2行 → "目  次" → 空1行 → TOC 域。"""
    _insert_blank_lines(doc, 2, page_break_first=True)
    _insert_section_title(doc, "目  次", outline_level=None)
    doc.add_paragraph()

    # TOC 域字段
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.line_spacing = Pt(18)
    p_toc.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p_toc.paragraph_format.first_line_indent = None

    run_begin = p_toc.add_run()
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    run_begin._element.append(fld_begin)

    run_instr = p_toc.add_run()
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' TOC \\o "1-2" \\u \\h '
    run_instr._element.append(instr)

    run_sep = p_toc.add_run()
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    run_sep._element.append(fld_sep)

    _set_run_font(p_toc.add_run("（请更新目录）"), FONT_TIMES, Pt(SIZE_XIAOSI), east_asia=FONT_SONGTI)

    run_end = p_toc.add_run()
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run_end._element.append(fld_end)


def insert_acknowledgments(doc, md_path: str) -> None:
    """致谢页：空2行 → "致  谢" → 空1行 → 正文。"""
    if not os.path.exists(md_path):
        print(f"[警告] 致谢文件不存在: {md_path}")
        return

    with open(md_path, "r", encoding="utf-8-sig") as f:
        content_text = "".join(f.readlines())
    content_text = re.sub(r'^# .*\n', '', content_text, count=1).strip()

    _insert_blank_lines(doc, 2, page_break_first=True)
    _insert_section_title(doc, "致  谢")

    p_empty = doc.add_paragraph()
    p_empty.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_empty.paragraph_format.space_before = Pt(0)
    p_empty.paragraph_format.space_after = Pt(0)
    p_empty.add_run(" ").font.size = Pt(SIZE_XIAOSI)

    p_body = doc.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_body.paragraph_format.line_spacing = LINE_SPACING_1_5
    p_body.paragraph_format.space_before = Pt(0)
    p_body.paragraph_format.space_after = Pt(0)
    pPr = p_body._element.get_or_add_pPr()
    ind = pPr.get_or_add_ind()
    ind.set(qn('w:firstLineChars'), '200')
    if qn('w:firstLine') in ind.attrib:
        del ind.attrib[qn('w:firstLine')]
    _set_run_font(p_body.add_run(content_text), FONT_TIMES, Pt(SIZE_XIAOSI), east_asia=FONT_SONGTI)


def insert_references(doc, md_path: str) -> None:
    """参考文献页：空2行 → "参 考 文 献" → 空1行 → 自动编号条目列表。"""
    if not os.path.exists(md_path):
        print(f"[警告] 参考文献文件不存在: {md_path}")
        return

    with open(md_path, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    refs = [line.strip() for line in lines if line.strip() and not line.strip().startswith("# ")]
    if not refs:
        return

    _insert_blank_lines(doc, 2, line_spacing=Pt(18), page_break_first=True)
    p_title = _insert_section_title(doc, "参 考 文 献")
    p_title.paragraph_format.line_spacing = Pt(18)

    p_empty = doc.add_paragraph()
    p_empty.paragraph_format.line_spacing = Pt(18)
    p_empty.paragraph_format.space_before = Pt(0)
    p_empty.paragraph_format.space_after = Pt(0)
    p_empty.add_run(" ").font.size = Pt(SIZE_XIAOSI)

    # 创建 Word 自动编号定义（[1] 格式）
    num_id = _setup_reference_numbering(doc)

    for i, ref in enumerate(refs):
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.line_spacing = Pt(18)
        p_ref.paragraph_format.space_before = Pt(0)
        p_ref.paragraph_format.space_after = Pt(0)
        p_ref.paragraph_format.first_line_indent = None

        if num_id is not None:
            pPr = p_ref._element.get_or_add_pPr()
            num_pr = OxmlElement('w:numPr')
            ilvl_elem = OxmlElement('w:ilvl')
            ilvl_elem.set(qn('w:val'), '0')
            num_pr.append(ilvl_elem)
            num_id_elem = OxmlElement('w:numId')
            num_id_elem.set(qn('w:val'), str(num_id))
            num_pr.append(num_id_elem)
            pPr.append(num_pr)

        # 书签供正文 [n] 超链接跳转
        bm_name = f"_Ref{i+1}"
        bm_id = str(1000 + i)
        bm_start = OxmlElement('w:bookmarkStart')
        bm_start.set(qn('w:id'), bm_id)
        bm_start.set(qn('w:name'), bm_name)
        p_ref._element.append(bm_start)

        _set_run_font(p_ref.add_run(ref), FONT_TIMES, Pt(SIZE_XIAOSI), east_asia=FONT_SONGTI)

        bm_end = OxmlElement('w:bookmarkEnd')
        bm_end.set(qn('w:id'), bm_id)
        p_ref._element.append(bm_end)


def _setup_reference_numbering(doc) -> 'int | None':
    """创建参考文献的 [1] 格式自动编号定义，返回 numId。"""
    try:
        numbering_elem = doc.part.numbering_part._element
    except Exception:
        print("[警告] 无法访问编号定义，参考文献将不使用自动编号。")
        return None

    abstract_nums = numbering_elem.findall(qn('w:abstractNum'))
    max_abstract_id = max((int(an.get(qn('w:abstractNumId'), '0')) for an in abstract_nums), default=0)

    nums = numbering_elem.findall(qn('w:num'))
    max_num_id = max((int(n.get(qn('w:numId'), '0')) for n in nums), default=0)

    next_abstract_id = max_abstract_id + 1
    next_num_id = max_num_id + 1

    abstract_num = OxmlElement('w:abstractNum')
    abstract_num.set(qn('w:abstractNumId'), str(next_abstract_id))

    multi_level_type = OxmlElement('w:multiLevelType')
    multi_level_type.set(qn('w:val'), 'hybridMultilevel')
    abstract_num.append(multi_level_type)

    lvl = OxmlElement('w:lvl')
    lvl.set(qn('w:ilvl'), '0')

    start = OxmlElement('w:start')
    start.set(qn('w:val'), '1')
    lvl.append(start)

    num_fmt = OxmlElement('w:numFmt')
    num_fmt.set(qn('w:val'), 'decimal')
    lvl.append(num_fmt)

    lvl_text = OxmlElement('w:lvlText')
    lvl_text.set(qn('w:val'), '[%1]')
    lvl.append(lvl_text)

    lvl_jc = OxmlElement('w:lvlJc')
    lvl_jc.set(qn('w:val'), 'left')
    lvl.append(lvl_jc)

    lvl_rpr = OxmlElement('w:rPr')
    lvl_rfonts = OxmlElement('w:rFonts')
    lvl_rfonts.set(qn('w:ascii'), FONT_TIMES)
    lvl_rfonts.set(qn('w:hAnsi'), FONT_TIMES)
    lvl_rfonts.set(qn('w:eastAsia'), FONT_SONGTI)
    lvl_rpr.append(lvl_rfonts)
    lvl_sz = OxmlElement('w:sz')
    lvl_sz.set(qn('w:val'), str(int(SIZE_XIAOSI * 2)))
    lvl_rpr.append(lvl_sz)
    lvl_sz_cs = OxmlElement('w:szCs')
    lvl_sz_cs.set(qn('w:val'), str(int(SIZE_XIAOSI * 2)))
    lvl_rpr.append(lvl_sz_cs)
    lvl.append(lvl_rpr)

    abstract_num.append(lvl)
    numbering_elem.append(abstract_num)

    num_elem = OxmlElement('w:num')
    num_elem.set(qn('w:numId'), str(next_num_id))
    abs_num_id_elem = OxmlElement('w:abstractNumId')
    abs_num_id_elem.set(qn('w:val'), str(next_abstract_id))
    num_elem.append(abs_num_id_elem)
    numbering_elem.append(num_elem)

    return next_num_id


def _setup_footer_page_number(section, number_format: str, start_at: int = 1) -> None:
    """配置节的页脚：居中页码，TNR 小五号。"""
    section.different_first_page_header_footer = False
    footer = section.footer
    footer.is_linked_to_previous = False
    for p in footer.paragraphs:
        p.clear()

    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    def _footer_run():
        run = p.add_run()
        _set_run_font(run, FONT_TIMES, Pt(SIZE_XIAOWU))
        return run

    # fldChar begin
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    _footer_run()._element.append(fld_begin)

    # instrText
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' PAGE \\* ROMAN ' if number_format == 'roman' else ' PAGE '
    _footer_run()._element.append(instr)

    # fldChar separate
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    _footer_run()._element.append(fld_sep)

    # 占位数字
    t = OxmlElement('w:t')
    t.text = str(start_at) if number_format == 'arabic' else 'I'
    _footer_run()._element.append(t)

    # fldChar end
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    _footer_run()._element.append(fld_end)

    # 页码格式和起始页码
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn('w:pgNumType'))
    if pgNumType is None:
        pgNumType = OxmlElement('w:pgNumType')
        sectPr.append(pgNumType)
    pgNumType.set(qn('w:start'), str(start_at))
    pgNumType.set(qn('w:fmt'), 'upperRoman' if number_format == 'roman' else 'decimal')


def fill_markdown_to_docx(docx_path: str, md_content: list, base_dir: str,
                          abstract_zh: str = "", abstract_en: str = "",
                          acknowledgments: str = "", references: str = "") -> None:
    """
    将解析后的 Markdown 内容填充到 .docx 文档末尾，并按格式要求排版。

    参数:
        docx_path: 目标 .docx 文件路径（模板页已存在）
        md_content: parse_markdown 返回的结构化内容列表
        base_dir: 解析图片相对路径的基准目录
        abstract_zh: 中文摘要 md 文件路径
        abstract_en: 英文摘要 md 文件路径
    """
    from docx import Document

    doc = Document(docx_path)

    # 清理模板末尾的空段落，避免在正文一级标题前产生多余空行
    while len(doc.paragraphs) > 0:
        last_p = doc.paragraphs[-1]
        # 检查段落是否为空且不包含分页符
        has_page_break = len(last_p._element.xpath('.//w:br[@w:type="page"]')) > 0
        if last_p.text.strip() == '' and not has_page_break:
            p_element = last_p._element
            p_element.getparent().remove(p_element)
        else:
            break

    # 模板为第 0 节；插入分节符，摘要+目录归入第 1 节（罗马页码）
    doc.add_section(WD_SECTION_START.NEW_PAGE)

    # 在正文前插入摘要页和目录页
    if abstract_zh:
        insert_abstract_page_zh(doc, abstract_zh)
    if abstract_en:
        insert_abstract_page_en(doc, abstract_en)
    insert_toc_page(doc)

    # 插入分节符（挂到目录最后一段上），正文归入第 2 节（阿拉伯页码）
    _end_section(doc, WD_SECTION_START.NEW_PAGE)

    first_h1 = True  # 第一个 h1 已由分节符分页，不再加分页符
    current_chapter = 0
    fig_counter = 0
    tbl_counter = 0
    eq_counter = 0
    for item in md_content:
        item_type = item["type"]

        if item_type == "empty":
            doc.add_paragraph()

        elif item_type == "h1":
            p = doc.add_paragraph()
            if not first_h1:
                run = p.add_run()
                run.add_break(WD_BREAK.PAGE)
            first_h1 = False
            format_heading1(p, item["text"])
            # 解析章号，重置节内计数器
            ch_match = re.match(r'(\d+)', item["text"])
            current_chapter = int(ch_match.group(1)) if ch_match else current_chapter + 1
            fig_counter = 0
            tbl_counter = 0
            eq_counter = 0

        elif item_type == "h2":
            p = doc.add_paragraph()
            format_heading2(p, item["text"])

        elif item_type == "h3":
            p = doc.add_paragraph()
            format_heading3(p, item["text"])

        elif item_type == "paragraph":
            p = doc.add_paragraph()
            format_body(p, item["text"])

        elif item_type == "display_math":
            eq_counter += 1
            p = doc.add_paragraph()
            format_display_math(p, item.get("text", ""), item.get("mathml", ""),
                                eq_number=f"({current_chapter}.{eq_counter})")

        elif item_type == "image":
            fig_counter += 1
            fig_number = f"图{current_chapter}.{fig_counter}"
            add_image_to_doc(doc, item["path"], item["alt"], base_dir, fig_number)

        elif item_type == "quote":
            p = doc.add_paragraph()
            format_quote(p, item["text"])

        elif item_type == "table":
            tbl_counter += 1
            # 若有表注，先居中排于表的上方
            if "caption" in item["data"]:
                p = doc.add_paragraph()
                caption_text = f"表{current_chapter}.{tbl_counter}  {item['data']['caption']}"
                format_table_caption(p, caption_text)
            add_three_line_table(doc, item["data"])

    # 正文后插入致谢和参考文献
    if acknowledgments:
        insert_acknowledgments(doc, acknowledgments)
    if references:
        insert_references(doc, references)

    # 配置页脚页码（doc.sections 已在 add_section 后自动更新）
    # 第 0 节: 模板（保留原样）
    # 第 1 节: 摘要+目录（罗马数字 I, II, III...）
    # 第 2 节: 正文（阿拉伯数字 1, 2, 3...）
    if len(doc.sections) >= 2:
        _setup_footer_page_number(doc.sections[1], 'roman', start_at=1)
    if len(doc.sections) >= 3:
        _setup_footer_page_number(doc.sections[2], 'arabic', start_at=1)

    doc.save(docx_path)
    print(f"[成功] Markdown 内容已填充并保存至: {os.path.abspath(docx_path)}")


# ── Image report collector ────────────────────────────────────────────────
_image_report = []  # (filename, size_kb, path)


def write_image_report(output_dir: str, md_file: str) -> None:
    """Write image report txt next to the output docx."""
    if not _image_report:
        return
    report_path = os.path.join(output_dir, "image_report.txt")
    entries = sorted(set(_image_report), key=lambda x: x[0])
    lines = [
        f"论文图片清单",
        f"来源: {md_file}",
        f"生成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"{'=' * 60}",
        "",
    ]
    total_kb = 0
    for name, size_kb, path in entries:
        total_kb += size_kb
        lines.append(f"  {name:<45s} {size_kb:>8.1f} KB")
    lines.append("")
    lines.append(f"{'─' * 60}")
    lines.append(f"  总计: {len(entries)} 个文件, {total_kb:.1f} KB")
    lines.append(f"{'=' * 60}")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[信息] 图片清单已保存: {report_path}")


# =============================================================================
# 主流程
# =============================================================================

def main():
    """主函数：串联复制模板、解析 Markdown、填充内容、保存文档。"""
    import argparse
    import time

    parser = argparse.ArgumentParser(description="将 Markdown 转换为毕业设计格式 Word 文档")
    parser.add_argument("--md", default="doc/thesis.md", help="输入 Markdown 文件路径")
    parser.add_argument("--out", default="output/thesis/刘青峰_221210100105_基于BIT的跨模态洪水淹没范围变化检测系统的设计与实现.docx", help="输出 Word 文件路径")
    parser.add_argument("--abstract-zh", default="doc/Abstract_zh.md", help="中文摘要 md 文件")
    parser.add_argument("--abstract-en", default="doc/Abstract_en.md", help="英文摘要 md 文件")
    parser.add_argument("--acknowledgments", default="doc/Acknowledgments.md", help="致谢 md 文件")
    parser.add_argument("--references", default="doc/References.md", help="参考文献 md 文件")
    parser.add_argument("--template-pages", type=int, default=1, help="复制模板页数")
    args = parser.parse_args()

    src_doc = "doc/5.docx"
    md_file = args.md
    output_docx = args.out

    if not os.path.exists(src_doc):
        print(f"[错误] 源文件不存在: {src_doc}")
        sys.exit(1)
    if not os.path.exists(md_file):
        print(f"[错误] Markdown 文件不存在: {md_file}")
        sys.exit(1)

    total_start = time.time()

    # 启动 Word（仅一次，步骤 1 和步骤 5 复用）
    word_app = None
    try:
        import win32com.client
        word_app = win32com.client.Dispatch("Word.Application")
        word_app.ScreenUpdating = False
        word_app.DisplayAlerts = False
    except ImportError:
        print("[警告] 缺少 pywin32，将跳过依赖 Word 的步骤。")

    # 步骤 1：复制模板
    step_start = time.time()
    print("=" * 60)
    print(f"步骤 1: 复制源文档前 {args.template_pages} 页作为模板...")
    print("=" * 60)

    temp_docx = "output/temp/_temp_first_n_pages.docx"
    ok = copy_doc_first_n_pages(src_doc, temp_docx, args.template_pages, word=word_app)
    if not ok:
        if word_app:
            word_app.Quit()
        print("[错误] 模板复制失败，程序终止。")
        sys.exit(1)
    print(f"[耗时] {time.time() - step_start:.2f}s")

    # 步骤 2：解析 Markdown
    step_start = time.time()
    print("\n" + "=" * 60)
    print("步骤 2: 解析 Markdown 文件...")
    print("=" * 60)

    md_data = parse_markdown(md_file)
    type_count = {}
    for item in md_data:
        type_count[item["type"]] = type_count.get(item["type"], 0) + 1
    print(f"[信息] 共解析 {len(md_data)} 个内容块。")
    for t, c in type_count.items():
        print(f"       - {t}: {c} 个")
    print(f"[耗时] {time.time() - step_start:.2f}s")

    # 步骤 3：填充内容
    step_start = time.time()
    print("\n" + "=" * 60)
    print("步骤 3: 填充 Markdown 内容并排版...")
    print("=" * 60)

    base_dir = os.path.dirname(os.path.abspath(md_file))
    fill_markdown_to_docx(temp_docx, md_data, base_dir,
                          abstract_zh=args.abstract_zh, abstract_en=args.abstract_en,
                          acknowledgments=args.acknowledgments, references=args.references)
    print(f"[耗时] {time.time() - step_start:.2f}s")

    # 图片清单
    out_dir = os.path.dirname(output_docx) if os.path.dirname(output_docx) else "."
    write_image_report(out_dir, md_file)

    # 步骤 4：重命名输出
    if os.path.exists(output_docx):
        os.remove(output_docx)
    os.rename(temp_docx, output_docx)

    # 步骤 5：刷新目录
    step_start = time.time()
    print("\n" + "=" * 60)
    print("步骤 5: 刷新目录...")
    print("=" * 60)
    if word_app:
        try:
            abs_out = os.path.abspath(output_docx)
            doc = word_app.Documents.Open(abs_out)

            toc_count = doc.TablesOfContents.Count
            print(f"[信息] 目录域数量: {toc_count}")
            if toc_count > 0:
                doc.TablesOfContents(1).Update()
                print("[信息] 目录已刷新。")
                doc.TablesOfContents(1).UpdatePageNumbers()
                print("[信息] 目录页码已更新。")

            for para in doc.Paragraphs:
                try:
                    if para.Style and para.Style.NameLocal.startswith("TOC "):
                        para.Range.Font.Bold = False
                        para.Range.Font.Size = SIZE_XIAOSI
                        para.Range.Font.Name = FONT_TIMES
                        para.Range.Font.NameFarEast = "宋体"
                        para.Range.ParagraphFormat.LineSpacingRule = 4  # wdLineSpaceExactly
                        para.Range.ParagraphFormat.LineSpacing = 18
                except Exception:
                    pass

            doc.Save()
        except Exception as e:
            print(f"[警告] 刷新目录失败（可手动操作）: {e}")
    else:
        print("[跳过] 无 Word 实例。")
    print(f"[耗时] {time.time() - step_start:.2f}s")

    # # 步骤 6：转 PDF
    # step_start = time.time()
    # print("\n" + "=" * 60)
    # print("步骤 6: 转 PDF...")
    # print("=" * 60)
    # if word_app:
    #     try:
    #         pdf_path = os.path.splitext(abs_out)[0] + ".pdf"
    #         doc.SaveAs2(pdf_path, FileFormat=17)
    #         doc.Close()
    #         print(f"[成功] PDF 已保存至: {pdf_path}")
    #     except Exception as e:
    #         print(f"[警告] 转 PDF 失败: {e}")
    # else:
    #     print("[跳过] 无 Word 实例。")
    # print(f"[耗时] {time.time() - step_start:.2f}s")

    # 关闭 Word
    if word_app:
        word_app.ScreenUpdating = True
        word_app.Quit()

    print("\n" + "=" * 60)
    print(f"全部完成！总耗时 {time.time() - total_start:.2f}s")
    print(f"输出文件: {os.path.abspath(output_docx)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
