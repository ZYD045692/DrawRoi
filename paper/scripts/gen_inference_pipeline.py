#!/usr/bin/env python3
"""Generate inference_pipeline.svg -- 图5.3 模型推理流水线.

Style conventions (matching system_architecture.svg):
  - White background #ffffff
  - No title text
  - White node fill + colored border (stroke-width 1.5, rx 8)
  - Font: Helvetica Neue, Helvetica, Arial, PingFang SC, Microsoft YaHei, sans-serif
  - L-shaped polyline connections (no diagonal lines through nodes)
  - Legend in bottom-right
  - Color scheme:
      green  (#22c55e) = data / storage
      orange (#f59e0b) = model / inference
      purple (#7c3aed) = business / backend
      red    (#ef4444) = feedback / cleanup
      gray   (#6b7280) = neutral / admin
"""

import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SCRIPT_DIR, "..", "output", "diagrams")
OUT_FILE = os.path.join(OUT_DIR, "inference_pipeline.svg")

# ── Style constants ──────────────────────────────────────────────────────────
FONT = ('"Helvetica Neue", Helvetica, Arial, '
        '"PingFang SC", "Microsoft YaHei", sans-serif')
BG = "#ffffff"
NODE_FILL = "#ffffff"
RX = 8
SW = "1.5"
TEXT_PRI = "#111827"
TEXT_SEC = "#6b7280"

# Palette
GREEN = "#22c55e"        # 数据/存储
ORANGE = "#f59e0b"       # 模型/推理
PURPLE = "#7c3aed"       # 业务/后端
RED = "#ef4444"          # 反馈/清理
GRAY = "#6b7280"         # 中性
ARROW_DATA = "#f97316"   # 数据流箭头

ARROW_COLORS = {
    "neutral": GRAY,
    "data": ARROW_DATA,
    "feedback": RED,
}


# ── SVG helpers ──────────────────────────────────────────────────────────────

def _markers():
    lines = []
    for mid, color in ARROW_COLORS.items():
        lines.append(
            f'    <marker id="arrow-{mid}" markerWidth="10" markerHeight="7" '
            f'refX="9" refY="3.5" orient="auto">')
        lines.append(
            f'      <polygon points="0 0, 10 3.5, 0 7" fill="{color}"/>')
        lines.append('    </marker>')
    return "\n".join(lines)


def _node(x, y, w, h, label, sublabel="", stroke=GRAY):
    """White rounded-rect node with colored border."""
    out = [
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{RX}" '
        f'fill="{NODE_FILL}" stroke="{stroke}" stroke-width="{SW}"/>'
    ]
    cx, cy = x + w / 2, y + h / 2
    if sublabel:
        out.append(f'  <text x="{cx}" y="{cy - 2}" text-anchor="middle" '
                   f'font-size="14" font-weight="600" fill="{TEXT_PRI}">{label}</text>')
        out.append(f'  <text x="{cx}" y="{cy + 14}" text-anchor="middle" '
                   f'font-size="12" font-weight="500" fill="{TEXT_SEC}">{sublabel}</text>')
    else:
        out.append(f'  <text x="{cx}" y="{cy + 5}" text-anchor="middle" '
                   f'font-size="14" font-weight="600" fill="{TEXT_PRI}">{label}</text>')
    return "\n".join(out)


def _line(x1, y1, x2, y2, key="neutral", sw="2.4", dash=None):
    dash_a = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{ARROW_COLORS[key]}" stroke-width="{sw}"'
        f'{dash_a} marker-end="url(#arrow-{key})"/>'
    )


def _poly(points, key="neutral", sw="2.4", dash=None):
    """L-shaped polyline with arrowhead."""
    dash_a = f' stroke-dasharray="{dash}"' if dash else ""
    pts = " ".join(f"{x},{y}" for x, y in points)
    return (
        f'  <polyline points="{pts}" fill="none" '
        f'stroke="{ARROW_COLORS[key]}" stroke-width="{sw}"'
        f'{dash_a} marker-end="url(#arrow-{key})"/>'
    )


def _legend(x, y, items):
    n = len(items)
    lw, lh = 200, 28 + n * 22
    out = [
        f'  <rect x="{x}" y="{y}" width="{lw}" height="{lh}" rx="6" '
        f'fill="#ffffff" stroke="#d1d5db" stroke-width="1"/>',
        f'  <text x="{x + 12}" y="{y + 22}" font-size="13" '
        f'font-weight="600" fill="#374151">图例</text>',
    ]
    for i, (ck, lbl) in enumerate(items):
        ly = y + 42 + i * 22
        out.append(
            f'  <line x1="{x + 12}" y1="{ly}" x2="{x + 44}" y2="{ly}" '
            f'stroke="{ARROW_COLORS[ck]}" stroke-width="1.8" '
            f'marker-end="url(#arrow-{ck})"/>')
        out.append(
            f'  <text x="{x + 52}" y="{ly + 4}" font-size="12px" '
            f'fill="{TEXT_SEC}">{lbl}</text>')
    return "\n".join(out)


# ── Main generation ──────────────────────────────────────────────────────────

def generate():
    W, H = 960, 672
    svg = []

    # Header
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" '
               f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    svg.append('  <style>')
    svg.append(f'    text {{ font-family: {FONT}; }}')
    svg.append('  </style>')
    svg.append('  <defs>')
    svg.append(_markers())
    svg.append('  </defs>')
    svg.append('')
    svg.append(f'  <rect width="{W}" height="{H}" fill="{BG}"/>')
    svg.append('')

    # ── Vertical layout: Step 1~3 ─────────────────────────────────────────
    CX = 480  # center x for all 3 vertical steps

    svg.append(_node(CX - 85, 3, 170, 55, "输入影像对", "opt + sar", GREEN))
    svg.append(_line(CX, 58, CX, 88))
    svg.append(_node(CX - 105, 88, 210, 55, "预处理", "缩放 256×256 / 归一化", ORANGE))
    svg.append(_line(CX, 143, CX, 173))
    svg.append(_node(CX - 130, 173, 260, 55, "神经网络前向传播",
                     "BIT / FC-EF / DSIFN / HAFF", ORANGE))
    svg.append('')

    # ── Row 2: Output logits ──────────────────────────────────────────────
    svg.append(_node(CX - 100, 263, 200, 45, "输出 logits (2通道)", stroke=ORANGE))
    svg.append(_line(CX, 228, CX, 263))
    svg.append('')

    # ── Row 3: Two branches ───────────────────────────────────────────────
    svg.append(_node(240, 348, 200, 55, "argmax", "二值变化掩码", ORANGE))
    svg.append(_poly([(400, 308), (400, 323), (340, 323), (340, 348)]))

    svg.append(_node(500, 348, 240, 55, "Softmax + Jet 映射", "概率热力图", ORANGE))
    svg.append(_poly([(560, 308), (560, 323), (620, 323), (620, 348)]))
    svg.append('')

    # ── Row 4: WebP encoding ──────────────────────────────────────────────
    svg.append(_node(240, 443, 200, 45, "WebP 编码", stroke=GREEN))
    svg.append(_line(340, 403, 340, 443))

    svg.append(_node(500, 443, 240, 45, "WebP 编码", stroke=GREEN))
    svg.append(_line(620, 403, 620, 443))
    svg.append('')

    # ── Row 5: Return + cleanup ───────────────────────────────────────────
    svg.append(_node(CX - 140, 533, 280, 48, "JSON / ZIP 返回业务层", stroke=PURPLE))
    svg.append(_poly([(340, 488), (340, 504), (440, 504), (440, 533)], "data"))
    svg.append(_poly([(620, 488), (620, 504), (520, 504), (520, 533)], "data"))

    svg.append(_node(CX - 90, 621, 180, 48, "推理结束", "卸载模型 + 释放显存", RED))
    svg.append(_line(CX, 581, CX, 621, "feedback", dash="5 3"))
    svg.append('')

    # ── Legend (bottom-right) ──────────────────────────────────────────────
    svg.append(_legend(700, 240, [
        ("neutral", "处理流程"),
        ("data", "数据流"),
        ("feedback", "清理/结束"),
    ]))

    svg.append('</svg>')

    # Write file
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(svg) + "\n")

    print(f"Generated: {OUT_FILE}")


if __name__ == "__main__":
    generate()
