#!/usr/bin/env python3
"""COM 生成模板 → 原始和副本分别填充 → 比对 MD5。"""
import os, hashlib, shutil, importlib.util, sys

def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

try:
    orig = load_mod(os.path.join(os.path.dirname(__file__), "convert_md_to_word.py"), "mod_orig")
except Exception as e:
    print(f"[FAIL] 加载原始脚本失败: {e}")
    sys.exit(1)

try:
    copy = load_mod(os.path.join(os.path.dirname(__file__), "convert_md_to_word copy.py"), "mod_copy")
except Exception as e:
    print(f"[FAIL] 加载副本脚本失败: {e}")
    sys.exit(1)

SRC = "doc/5.docx"
MD_FILE = "doc/thesis.md"
TMPL = "output/temp/_test_template.docx"

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

print("COM 复制模板...")
orig.copy_doc_first_n_pages(SRC, TMPL, 1)

data = orig.parse_markdown(MD_FILE)
base = os.path.dirname(os.path.abspath(MD_FILE))

results = []
labels = []
for label, mod in [("原始脚本", orig), ("副本脚本", copy)]:
    work = f"output/temp/_test_fill_{label}.docx"
    shutil.copy2(TMPL, work)
    # 不加 try，改造脚本有错直接暴露
    mod.fill_markdown_to_docx(work, data, base,
        abstract_zh="doc/Abstract_zh.md", abstract_en="doc/Abstract_en.md",
        acknowledgments="doc/Acknowledgments.md", references="doc/References.md")
    h = md5(work)
    print(f"  {label}: {h}")
    results.append(h)
    labels.append(label)
    os.remove(work)

os.remove(TMPL)

print()
if results[0] == results[1]:
    print(f"[OK] 一致 (MD5: {results[0]})")
else:
    print(f"[FAIL] 不一致")
    print(f"  {labels[0]}: {results[0]}")
    print(f"  {labels[1]}: {results[1]}")
