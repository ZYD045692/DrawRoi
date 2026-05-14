#!/usr/bin/env python3
"""Generate batch_detection_flow.svg -- ISO 5807 compliant flowchart

All nodes left-aligned at x=310, centred at 400.
Arrow tips stop 2 px short of node borders to avoid overlap.
Parallelogram height increased to 60 px for visual balance.
"""

import os

STROKE = "#374151"
FILL   = "#ffffff"
TEXT   = "#1f2937"
FLOW   = "#374151"
FONT   = '"SimHei", "Microsoft YaHei", sans-serif'

X  = 310         # unified left edge
W  = 180         # unified width (rect / para / predefined)
RH = 50          # unified rect / predefined / ellipse height
PH = 60          # parallelogram height (visually compensated)
DH = 70          # diamond height
SKEW = 15
SIDE = 8
CX = 400
FS = 14
LS = 13

W_CANVAS, H_CANVAS = 800, 1200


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
        a(f'  <path d="M{x+SKEW},{y} L{x+W},{y} L{x+W-SKEW},{y+PH} '
          f'L{x},{y+PH} Z" fill="{FILL}" stroke="{STROKE}" stroke-width="1.5"/>')
        a(f'  <text x="{x+W/2}" y="{y+PH/2+5}" text-anchor="middle" '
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

    # 2. Upload ZIP (parallelogram, height=60)
    parallelogram(X, 110, "上传ZIP包")
    arrow(CX, 170, CX, 198)         # 200 - 2

    # 3. Decompress & validate directory
    rect(X, 200, "解压校验目录")
    arrow(CX, 250, CX, 278)         # 280 - 2

    # 4. Structure valid?
    diamond(CX, 280, "结构合法?")
    # Yes
    arrow(CX, 350, CX, 378)         # 380 - 2
    lbl(CX + 8, 368, "是")
    # No
    nx = X + W + 60                 # 550
    arrow(CX + W/2, 315, nx - 2, 315)
    lbl(519, 307, "否", "middle")

    # No-branch
    rect(nx, 290, "返回错误")
    arrow(nx + W/2, 340, nx + W/2, 388)   # 390 - 2
    ellipse(nx + W/2, 415, "结束")

    # 5. Pair images
    rect(X, 380, "配对影像")
    arrow(CX, 430, CX, 458)         # 460 - 2

    # 6. Create detail records
    rect(X, 460, "创建明细")
    arrow(CX, 510, CX, 538)         # 540 - 2

    # 7. Batch packaging
    rect(X, 540, "分批打包")
    arrow(CX, 590, CX, 618)         # 620 - 2

    # 8. Send to model service
    rect(X, 620, "发送模型")
    arrow(CX, 670, CX, 698)         # 700 - 2

    # 9. Batch inference
    predefined(X, 700, "批量推理")
    arrow(CX, 750, CX, 778)         # 780 - 2

    # 10. Decompress results
    rect(X, 780, "解压结果")
    arrow(CX, 830, CX, 858)         # 860 - 2

    # 11. Update detail status
    rect(X, 860, "更新明细")
    arrow(CX, 910, CX, 938)         # 940 - 2

    # 12. All completed?
    diamond(CX, 940, "全部完成?")
    # Yes
    arrow(CX, 1010, CX, 1038)       # 1040 - 2
    lbl(CX + 8, 1028, "是")
    # No: shortened loop back to "decompress results"
    loop_y = 780 + RH / 2           # centre of "解压结果" = 805
    a(f'  <path d="M{CX-W/2},{975} L280,{975} L280,{loop_y} L{X-2},{loop_y}" '
      f'fill="none" stroke="{FLOW}" stroke-width="1.5" stroke-linejoin="round" '
      f'marker-end="url(#arrow)"/>')
    lbl(285, 967, "否")

    # 13. Update main task
    rect(X, 1040, "更新主任务")
    arrow(CX, 1090, CX, 1118)       # 1120 - 2 (ellipse top = 1145-25=1120)

    # 14. End
    ellipse(CX, 1145, "结束")

    a('</svg>')
    return "\n".join(lines)


def main():
    out_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "output", "diagrams"
    )
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "batch_detection_flow.svg")
    svg = build_svg()
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated: {os.path.abspath(out_file)}")


if __name__ == "__main__":
    main()
