# utils/ 转换工具说明

## 流程概览

```
doc/5.docx ──┐
              ├── copy_doc_first_n_pages() ──► 模板 .docx（前 N 页）
doc/thesis.md ┤
              ├── parse_markdown() ──► 结构化内容列表
              │
              └── fill_markdown_to_docx() ──► 最终 .docx
                    ├── insert_abstract_page_zh()   中文摘要
                    ├── insert_abstract_page_en()   英文摘要
                    ├── insert_toc_page()           目录页
                    ├── 正文（标题/段落/图片/表格/公式）
                    ├── insert_acknowledgments()    致谢
                    └── insert_references()         参考文献
              │
              └── Word COM ──► 刷新目录 + 转 PDF
```

## 运行方式

```bash
cd paper
uv run python "utils/convert_md_to_word copy.py"
```

常用参数：
- `--md doc/thesis.md` 输入 Markdown
- `--out output/thesis/thesis.docx` 输出路径
- `--template-pages 1` 模板页数

## 验证

```bash
uv run python utils/test_verify.py
```

比较原始脚本与改造副本的 MD5 输出，`[OK] 一致` 即通过。

## 格式规范

### 图片

Markdown 中以 `![图注文字](path/to/img.png)` 插入。图注居中，5号宋体，图序与图题间空一个汉字距。

### 表格

三线表格式，Markdown 标准语法。表注格式：`表X.Y  标题` 紧接表格上方。表头加粗，五号字体，仅保留顶线、表头底线和表格底线。

### 公式

- 块级：`<math display="block">...</math>`（MathML，转为 Word 原生 OMML）或 `$$...$$`
- 行内：`<math>...</math>`（嵌入正文段落中自动识别）

### 转换要求

1. 一级标题（`#`）前自动插入分页符
2. 摘要/目录/致谢/参考文献各起新节，页码独立编号
3. 目录域由 Word COM 自动刷新
4. PDF 由 Word COM 另存为（FileFormat=17）
