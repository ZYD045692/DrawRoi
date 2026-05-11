# utils/ 转换工具说明

## 流程概览

```
doc/5.docx ──┐
              ├── copy_doc_first_n_pages() ──► 模板 .docx（前 N 页）
doc/thesis.md ┤
              ├── parse_markdown() ──► 结构化内容列表
              │
              └── fill_markdown_to_docx() ──► 最终 .docx
                    ├── insert_abstract_page_zh()   中文摘要（I）
                    ├── insert_abstract_page_en()   英文摘要
                    ├── insert_toc_page()           目录页
                    ├── 正文（标题/段落/图片/表格/公式/引用）
                    ├── insert_acknowledgments()    致谢
                    └── insert_references()         参考文献（[1] 自动编号 + 书签）

              ├── 第 1 节：罗马页码（摘要 + 目录）
              ├── 第 2 节：阿拉伯页码（正文 + 致谢 + 参考文献）
              │
              └── Word COM ──► 刷新目录 + 转 PDF
```

## 运行方式

```bash
cd paper
uv run python "utils/convert_md_to_word.py"
```

常用参数：
- `--md doc/thesis.md` 输入 Markdown
- `--out output/thesis/thesis.docx` 输出路径
- `--template-pages 1` 模板页数
- `--abstract-zh doc/Abstract_zh.md` 中文摘要
- `--abstract-en doc/Abstract_en.md` 英文摘要
- `--acknowledgments doc/Acknowledgments.md` 致谢
- `--references doc/References.md` 参考文献

## 格式规范

### 标题

| 级别 | 字体 | 字号 | 英文/数字 | 行距 |
|------|------|------|-----------|------|
| 一级 `#` | 黑体加粗 | 小三 | Times New Roman | 1.5 倍，段前段后 0.5 行 |
| 二级 `##` | 黑体加粗 | 四号 | Times New Roman | 1.5 倍 |
| 三级 `###` | 黑体 | 小四 | Times New Roman | 1.5 倍 |

### 正文

小四号宋体（中文）+ Times New Roman（英文/数字），两端对齐，首行缩进 2 字符，1.5 倍行距。

### 图片

Markdown: `![图注文字](path/to/img.png)`（不写图号，程序自动编号）

渲染：图片 5.5 英寸居中，图注 `图X.Y  文字` 五号宋体居中。支持 SVG 直接嵌入。

### 表格

三线表，Markdown 标准语法。表注为非空行且下一行为 `|` 表格时自动识别。表头加粗，五号字体，仅保留顶线、表头底线和表格底线，跨页重复表头。表号自动生成 `表X.Y`，五号宋体居中。

### 公式

- 块级：`<math display="block">...</math>`（MathML → Word 原生 OMML）或 `$$...$$`
- 行内：`<math>...</math>`（嵌入正文段落）
- 字号：Cambria Math 小四（表格内五号）
- 编号：自动分章 `(X.Y)`，右顶格排（通过制表位实现）

### 文献引用

- 正文 `[1]` → 上标 （`[1]` 上升为右上角）TNR 小四 + 超链接，Ctrl+单击跳转参考文献
- 多条引用 `[2,3]`、`[1-3]` → 链接到第一个编号的书签
- 参考文献列表自动编号 `[1]` 格式，五号 TNR + 宋体
- 参考文献条目自带书签 `_Ref{n}`

### 图/表/公式编号

三者均从 h1 提取章号，每章内分别自增。h1 文本格式为 `# 1  绪论`（数字开头），章节切换时计数器归零。

### 分节与页码

```
第 0 节：模板页（保留原样）
第 1 节：中文摘要 + 英文摘要 + 目录 → 罗马数字 I, II, III...
第 2 节：正文 + 致谢 + 参考文献 → 阿拉伯数字 1, 2, 3...
```

分节符直接挂在段落 pPr 上（`_end_section()`），不产生多余空行。

### 字体配置

- `_set_run_font()` 同时设 `w:eastAsia`（中文）、`w:ascii`（西文）、`w:hAnsi`（扩展西文）
- 空格在中英文场景中自动使用对应字体
- OMML 公式包在 `w:r` 中显式设字号，确保大小与正文一致

### 引用/注释

`> text` 格式，小四号宋体 + TNR，两端对齐，首行缩进 2 字符。

### 目录

自动插入 TOC 域（`\o "1-2" \u \h`），生成后由 Word COM 刷新目录与页码。

## 注意事项

1. Markdown 文件需 UTF-8 编码（允许 BOM，程序用 `utf-8-sig` 自动剔除）
2. 一级标题前自动插入分页符（第一个 h1 除外，已由分节符分页）
3. 图片路径为相对路径，相对于 thesis.md 所在目录
4. 运行环境需安装 python-docx（文档生成）和 pywin32（Word COM 操作）
5. Windows 环境下 Word COM 用于：复制模板、刷新目录、转 PDF
