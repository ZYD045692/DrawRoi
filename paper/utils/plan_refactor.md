# 改造 `convert_md_to_word copy.py`

## 目标

清理冗余、优化结构、加速 PDF，**不改变输出**。

## 改造项

1. 优化流程提示，加入耗时统计 ✅
2. 抽取重复代码 ✅
3. 删除死代码 ✅
4. 合并 import ✅
5. 优化冗余逻辑 ✅
6. 理清分区结构 ✅
7. 优化 PDF 生成速度 ✅

## 规范

1. 只改 `paper/utils/convert_md_to_word copy.py`（可在 `tmp/` 下写辅助脚本）
2. 先改 Word 部分，再优化 PDF，分阶段验证
3. 不改变输出
4. 定时回顾本文档避免上下文遗忘和幻觉
5. 交付时在 `utils/` 下生成 README，说明流程、图、表的格式规范及转换要求
6. 交付前再测一次确保完全正确
7. 验证通过后连续跑 3 次确认稳定性；每次间隔至少 5 秒，避免 Word COM 快速开关导致异常

## 验证流程

```bash
cd paper
uv run python utils/test_verify.py
```

应输出 `[OK] 一致`。改造前后 MD5 一致即通过。

## 已完成改造摘要

### 1. 优化流程提示，加入耗时统计
- main() 每个步骤添加 `time.time()` 耗时统计，输出 `[耗时] X.XXs`

### 2. 抽取重复代码
- `_set_run_font()`: 统一字体/字号/粗体/斜体/颜色设置（消除 30+ 处重复的 5-7 行字体设置块）
- `_insert_blank_lines()`: 统一空白行插入（带可选分页符）
- `_insert_section_title()`: 统一分节标题插入（小三黑体，可选大纲级别）
- `_add_inline_math_paragraph()`: 统一行内公式拆分与追加逻辑

### 3. 删除死代码
- `extract_doc_first_n_pages_text()`: 调试用函数，主流程从未调用
- `FONT_FANGSONG`: 定义但从未使用的常量
- `from pathlib import Path`: 未使用的 import

### 4. 合并 import
- `from docx.shared import RGBColor` 从函数内移到文件顶部
- `from docx.shared import Inches` 从 `add_image_to_doc` 内移到文件顶部

### 5. 优化冗余逻辑
- `format_image_caption` / `format_table_caption` 合并为一个函数（`format_table_caption = format_image_caption`）
- `_add_body_run` 从 15 行简化为 3 行
- `format_display_math` 从 25 行简化为 12 行
- `_setup_footer_page_number` 用内部 `_footer_run()` 消除 5 处重复的字体设置
- `insert_references` 提取 `_setup_reference_numbering()` 独立函数

### 6. 理清分区结构
- 更新 section 注释为简洁中文标题

### 7. 优化 PDF 生成速度
- 添加 `word.ScreenUpdating = False` 避免屏幕刷新开销
- 添加 `word.DisplayAlerts = False` 避免弹窗阻塞
- 退出前恢复 `word.ScreenUpdating = True`
