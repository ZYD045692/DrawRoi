# paper — 毕业设计说明书

毕业设计论文的 Markdown → Word/PDF 转换工具链。论文主题为"基于 BIT-BGM 的跨模态遥感影像洪灾变化检测系统设计与实现"。

## 目录结构

```
paper/
├── pyproject.toml                # 依赖（uv 管理）
├── uv.lock                       # 锁文件
├── doc/                          # 论文源文件
│   ├── thesis.md                 # 论文正文（~800 行，含 MathML 公式）
│   ├── Abstract_zh.md            # 中文摘要
│   ├── Abstract_en.md            # 英文摘要
│   ├── Acknowledgments.md        # 致谢
│   ├── References.md             # 参考文献（23 条被引 + 未引条目）
│   ├── references_all.md         # 完整文献库
│   ├── TODO.md                   # 改动清单
│   └── 5.docx                    # 封面模板
├── output/
│   ├── diagrams/                 # 论文插图（SVG+PNG）
│   └── thesis/
│       └── 刘青峰_221210100105_基于BIT的跨模态洪水淹没范围变化检测系统的设计与实现.docx/pdf
├── references/                    # 模型改进参考文档
│   ├── BIT_改进说明.md
│   └── BGM_相关论文对比.md
├── utils/
│   └── convert_md_to_word.py     # 核心转换脚本（~1670 行）
├── scripts/                       # 图表生成脚本 + 调试测试
│   ├── plot_training_curves.py   # 训练曲线
│   └── gen_*.py                  # 其他图表生成
├── rsvg/rsvg-convert.exe         # SVG→PNG 转换
├── pictures/                     # 论文插图原图
└── tmp/                           # 临时文件
```

## 技术栈

| 分类 | 技术 |
|------|------|
| 语言 | Python ≥3.13 |
| 包管理 | uv |
| Word 处理 | python-docx + pywin32 (Windows COM) |
| 公式转换 | latex2word（LaTeX → OMML） |
| 图表生成 | matplotlib + graphviz |
| 图片处理 | rsvg-convert (SVG→PNG) |

## 运行

```bash
cd paper
uv run python utils/convert_md_to_word.py \
  --md doc/thesis.md --out output/thesis/thesis.docx \
  --abstract-zh doc/Abstract_zh.md \
  --abstract-en doc/Abstract_en.md \
  --acknowledgments doc/Acknowledgments.md \
  --references doc/References.md
```

## SVG 转 PNG

```bash
cd paper
./rsvg/rsvg-convert.exe -w 1920 -o output/diagrams/file.png output/diagrams/file.svg
```

## Markdown 源文件要求

转换脚本对 Markdown 源文件的格式有特定要求，只有满足以下规则才能正确生成 Word 文档。

### 标题

| 级别 | Markdown | 格式要求 |
|------|----------|---------|
| 一级 | `# 1  绪论` | 文本必须以数字开头（用于提取章号，如 `1`、`2`…） |
| 二级 | `## 1.1  研究背景` | 无特殊要求 |
| 三级 | `### 1.1.1  传统方法` | 无特殊要求 |

**空格处理**：标题编号与文字之间可以有多个空格，程序会自动转换为宋体小四空格，标题文字为黑体。

### 正文

纯文字段落，直接写即可。行内支持：
- `$...$` 行内 LaTeX 公式 → 转为 Word 原生 OMML
- `[1]`、`[2,3]`、`[1-3]` → 上标超链接，指向参考文献

### 图片

```markdown
![图注文字](../pictures/file.png)
```

- alt 文本中**不写图号**（程序自动生成 `图X.Y`）
- 路径为相对路径，相对于 `doc/thesis.md` 所在目录
- 支持格式：PNG、JPG、WebP、SVG

### 表格

```markdown
表注文字
| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 数据 | 数据 | 数据 |
```

- 表注行必须**紧跟表格**（中间无空行），程序自动识别
- 表注中**不写表号**（程序自动生成 `表X.Y`）
- 表注行不能以 `|` 开头
- 单元格内支持 `$...$` 行内公式

### 公式

**块级公式**（单独成行，自动编号）：使用 LaTeX 语法，前后各两个美元符号。

```latex
$$
E = mc^2
$$
```

**行内公式**（嵌入正文）：使用单个美元符号包裹。

```latex
Einstein 的 $E = mc^2$ 公式
```

公式使用 `latex2word` 库（基于 LaTeXML）转换为 Word 原生 OMML 公式，支持 LaTeX 标准数学语法。

### 文献引用

正文 `[1]` 自动渲染为上标超链接，参考文献列表自动编号。多条引用可用 `[2,3]`、`[1-3]`。引用编号从 1 开始，`[0]` 等不会被识别。

### 摘要 / 致谢 / 参考文献

各自在独立 md 文件中，通过命令行参数传入。文件结构：

```
Abstract_zh.md → 以 "# " 开头的一级标题（标题行被忽略）
Abstract_en.md → 以 "# Abstract" 或 "## Abstract" 开头
Acknowledgments.md → 以 "# " 开头的一级标题（标题行被忽略）
References.md → 被引条目以 `# 数字` 开头，紧跟 `## 标签`、`### 文献解释`、作者行；未引条目以 `#`（空）开头。转换脚本仅识别 `# 数字` 条目并按编号排序输出
```

### 不支持的语法

以下 Markdown 格式不会被转换，会保持原样输出：
- `**粗体**`、`*斜体*`
-  `` `代码`  `` 
- `[链接](url)`
- `<math>…</math>` MathML 公式（已弃用，改用 `$…$` LaTeX）

## 注意事项

- 必须在 Windows 上运行（依赖 pywin32 + Microsoft Word COM）
- Word COM 用于：复制模板页、刷新目录域、另存为 PDF
- 图片路径为相对路径，相对于 `doc/thesis.md` 所在目录
- 封面模板为 `doc/5.docx`（旧版 .doc 不支持直接作为 python-docx 模板）
- 参考文献仅在 `# 数字` 标记时被引用，按编号顺序排列
