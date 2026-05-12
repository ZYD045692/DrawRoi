#!/usr/bin/env python3
"""Generate single_detection_flow.svg -- ISO 5807 compliant flowchart

All nodes left-aligned at x=310, centred at 400.
Arrow tips stop 2 px short of node borders to avoid overlap.
"""

import os

STROKE = "#374151"
FILL   = "#ffffff"
TEXT   = "#1f2937"
FLOW   = "#374151"
FONT   = '"SimHei", "Microsoft YaHei", sans-serif'

X  = 310         # unified left edge
W  = 180         # unified width (rect / para / predefined)
RH = 50          # unified height
DH = 70          # diamond height
SKEW = 15
SIDE = 8
CX = 400
FS = 14
LS = 13

W_CANVAS, H_CANVAS = 800, 1050


def build_svg() -> str:
    lines = []
    a = lines.append

    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_CANVAS} {H_CANVAS}" width="{W_CANVAS}" height="{H_CANVAS}">')
    a(f'  <style>text {{ font-family: {FONT}; }}</style>')
    a('  <defs>')
    a('    <marker id="arrow" viewBox="0 0 10 7" refX="9" refY="3.5" '
      'markerWidth="10" markerHeight="7" orient="auto">')
    a('      <path d="M0,0 L10,3.5 L0,7 Z" fill="#374151"/>')
    a('    </marker>')
    a('  </defs>')
    a(f'  <rect width="{W_CANVAS}" height="{H_CANVAS}" fill="#ffffff"/>')

    # ---- helpers ----
    def ellipse(cx, cy, label):
        a(f'  <ellipse cx="{cx}" cy="{cy}" rx="50" ry="25" fill="{FILL}" '
          f'stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <text x="{cx}" y="{cy+5}" text-anchor="middle" '
          f'font-size="{FS}" fill="{TEXT}">{label}</text>')

    def rect(x, y, label):
        a(f'  <rect x="{x}" y="{y}" width="{W}" height="{RH}" fill="{FILL}" '
          f'stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <text x="{x+W/2}" y="{y+RH/2+5}" text-anchor="middle" '
          f'font-size="{FS}" fill="{TEXT}">{label}</text>')

    def parallelogram(x, y, label):
        a(f'  <path d="M{x+SKEW},{y} L{x+W},{y} L{x+W-SKEW},{y+RH} '
          f'L{x},{y+RH} Z" fill="{FILL}" stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <text x="{x+W/2}" y="{y+RH/2+5}" text-anchor="middle" '
          f'font-size="{FS}" fill="{TEXT}">{label}</text>')

    def diamond(cx, cy, label):
        a(f'  <polygon points="{cx},{cy} {cx+W/2},{cy+DH/2} {cx},{cy+DH} '
          f'{cx-W/2},{cy+DH/2}" fill="{FILL}" stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <text x="{cx}" y="{cy+DH/2+5}" text-anchor="middle" '
          f'font-size="{FS}" fill="{TEXT}">{label}</text>')

    def predefined(x, y, label):
        a(f'  <rect x="{x}" y="{y}" width="{W}" height="{RH}" fill="{FILL}" '
          f'stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <line x1="{x+SIDE}" y1="{y}" x2="{x+SIDE}" y2="{y+RH}" '
          f'stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <line x1="{x+W-SIDE}" y1="{y}" x2="{x+W-SIDE}" y2="{y+RH}" '
          f'stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <text x="{x+W/2}" y="{y+RH/2+5}" text-anchor="middle" '
          f'font-size="{FS}" fill="{TEXT}">{label}</text>')

    def arrow(x1, y1, x2, y2):
        a(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{FLOW}" '
          f'stroke-width="1.5" marker-end="url(#arrow)"/>')

    def lbl(x, y, text, anchor="start"):
        a(f'  <text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{LS}" '
          f'fill="{TEXT}">{text}</text>')

    # -----------------------------------------------------------------------
    # Main flow
    # -----------------------------------------------------------------------
    # 1. Start
    ellipse(CX, 55, "开始")
    arrow(CX, 80, CX, 108)          # 110 - 2

    # 2. Upload image pair
    parallelogram(X, 110, "上传影像对")
    arrow(CX, 160, CX, 188)         # 190 - 2

    # 3. Validate format & size
    rect(X, 190, "校验格式与大小")
    arrow(CX, 240, CX, 268)         # 270 - 2

    # 4. Format valid?
    diamond(CX, 270, "格式有效?")
    # Yes
    arrow(CX, 340, CX, 368)         # 370 - 2
    lbl(CX + 8, 358, "是")
    # No
    nx = X + W + 60                 # 310 + 180 + 60 = 550
    arrow(CX + W/2, 305, nx - 2, 305)
    lbl(519, 297, "否", "middle")

    # No-branch
    rect(nx, 280, "返回错误")
    arrow(nx + W/2, 330, nx + W/2, 388)   # 390 - 2
    ellipse(nx + W/2, 415, "结束")

    # 5. Select model & submit
    parallelogram(X, 370, "选择模型并提交")
    arrow(CX, 420, CX, 448)         # 450 - 2

    # 6. Create task record
    rect(X, 450, "创建任务记录")
    arrow(CX, 500, CX, 528)         # 530 - 2

    # 7. Async inference dispatch
    rect(X, 530, "异步推理调度")
    arrow(CX, 580, CX, 608)         # 610 - 2

    # 8. Model inference
    predefined(X, 610, "模型推理")
    arrow(CX, 660, CX, 688)         # 690 - 2

    # 9. Save results & update DB
    rect(X, 690, "保存结果更新库")
    arrow(CX, 740, CX, 768)         # 770 - 2

    # 10. Push notification
    rect(X, 770, "推送完成通知")
    arrow(CX, 820, CX, 848)         # 850 - 2

    # 11. Display results
    parallelogram(X, 850, "展示检测结果")
    arrow(CX, 900, CX, 928)         # 930 - 2

    # 12. End
    ellipse(CX, 955, "结束")

    a('</svg>')
    return "\n".join(lines)


def main():
    out_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "output", "diagrams"
    )
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "single_detection_flow.svg")
    svg = build_svg()
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated: {os.path.abspath(out_file)}")


if __name__ == "__main__":
    main()
