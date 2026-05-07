# paper — 毕业设计说明书

毕业设计论文的 MD→Word/PDF 转换工具项目。论文主题为"**基于 BIT 的跨模态遥感影像洪灾变化检测系统设计与实现**"。

---

## 目录结构

```
paper/
├── pyproject.toml               # Python >=3.13，依赖 uv 管理
├── uv.lock                      # 依赖锁文件
├── uv.md                        # uv 使用指南
│
├── doc/                         # 论文源文件
│   ├── thesis.md                # 论文正文（完整，~672 行，含 MathML 公式）
│   ├── Abstract_zh.md           # 中文摘要
│   ├── Abstract_en.md           # 英文摘要
│   ├── Acknowledgments.md       # 致谢
│   ├── References.md            # 参考文献
│   ├── 5.毕业设计说明书 - 2026版.doc  # 封面模板 (.doc 格式)
│   └── TODO.md                  # 写作待办
│
├── output/                      # 生成物
│   ├── diagrams/                # 论文插图（14+ 张 PNG/SVG）
│   └── thesis/
│       ├── thesis.docx          # 最终生成的 Word 版论文
│       └── thesis.pdf           # 最终生成的 PDF 版论文
│
├── utils/
│   └── convert_md_to_word.py    # 核心转换脚本（~1400 行）
│
├── 1/                           # 系统截图（11 张 UUID 命名的 PNG）
└── doc/*.md                     # 摘要、致谢、参考文献等独立片段
```

## 技术栈

| 分类 | 技术 |
|------|------|
| 语言 | Python ≥3.13 |
| 包管理器 | uv |
| Word 处理 | python-docx 1.2 + pywin32 311（Windows COM） |
| 公式转换 | 自定义 MathML → OMML 转换 |

## 转换流程

```
doc/thesis.md                        doc/Abstract_zh.md
      │                                     │
      │                                     │
      ▼                                     ▼
utils/convert_md_to_word.py ──────► output/thesis/thesis.docx
      │                                       │
      │ pywin32 (Word COM)                    │ pywin32 SaveAs2
      ▼                                       ▼
 封面模板 doc/*.doc                  output/thesis/thesis.pdf
```

## Markdown 格式规则

### 一级标题
- `# 标题` → 小三号黑体加粗，**左对齐**，段前段后 0.5 行
- 空格部分自动设为宋体小四

### 二级标题
- `## 标题` → 四号黑体加粗，左对齐，段前段后 0 行
- 空格部分自动设为宋体小四

### 三级标题
- `### 标题` → 小四号黑体，左对齐，段前段后 0 行

### 正文
- 纯文字段落 → 小四号宋体+TNR，两端对齐，1.5 倍行距，首行缩进 2 字符

### 图片
- `![图X.X 图注](路径)` → 居中，下方五号宋体图注，宽度 5.5 英寸

### 表注与表格
- **表注**：`表X.X 标题`（下一行紧跟 `|` 表格）→ 上方居中五号宋体
- **表格**：Markdown 表格 `|...|` → 五号字三线表（仅顶线、表头底线、表格底线）

### 公式
- **块级公式**：`<math display="block">...</math>` → Cambria Math，居中对齐
- **行内公式**：`<math display="inline">...</math>` → 嵌入正文，自动转换 OMML 原生格式
- 兼容 `$$...$$` 格式

### 引用
- `> 内容` → 五号宋体+TNR，两端对齐，首行缩进

### 摘要与目录页

| 页面 | 来源 | 标题格式 |
|------|------|---------|
| **中文摘要** | `doc/Abstract_zh.md` | "摘  要"（硬编码，小三黑体居中） |
| **英文摘要** | `doc/Abstract_en.md` | "Title  " 标签加粗 + 论文标题下划线 → "Abstract" 标题 → 正文 → "Keywords  " 标签 |
| **目录** | 自动生成 | "目  次"（硬编码，小三黑体居中），TOC 域 `\o "1-2"` |
| **致谢** | `doc/Acknowledgments.md` | "致  谢"（硬编码，小三黑体居中） |
| **参考文献** | `doc/References.md` | "参 考 文 献"（硬编码，小三黑体居中），`[1]` 自动编号 |

注意：行内 Markdown（如 `**粗体**`、`*斜体*`、`` `代码` ``）不会被转换，保持原样输出。

## 启动

```bash
# 生成 Word 论文
uv run python utils/convert_md_to_word.py

# 指定输出路径
uv run python utils/convert_md_to_word.py --out output/thesis/thesis.docx
```

依赖 Windows（pywin32 需要安装 Microsoft Word）和封面模板模板文件 `doc/5.毕业设计说明书 - 2026版.doc`。

## 注意

- 转换脚本 `convert_md_to_word.py` 必须在 **Windows** 上运行（依赖 `pywin32` + Microsoft Word COM）
- 论文插图使用 `matplotlib` 生成模拟数据曲线，非真实训练记录
