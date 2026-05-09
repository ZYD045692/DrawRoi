#!/usr/bin/env python3
"""Generate file_storage.svg — 图5.1 文件存储数据流图

Data flow: user/batch upload -> FileService (WebP conversion) -> optical/SAR dirs;
TaskSimulator reads preprocessed images, writes masks & heatmaps to result dirs;
user client accesses all stored files via /pictures/** static resource mapping.
"""

import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "diagrams")
OUT_FILE = os.path.join(OUT_DIR, "file_storage.svg")

# ── Colour palette ───────────────────────────────────────────────
BLUE_STROKE   = "#3b82f6"   # user / frontend
PURPLE_STROKE = "#7c3aed"   # business / backend
GREEN_STROKE  = "#22c55e"   # data / storage
ORANGE_STROKE = "#f59e0b"   # model / inference
GRAY_STROKE   = "#6b7280"   # control flow / neutral

FONT = ('"Helvetica Neue", Helvetica, Arial, '
        '"PingFang SC", "Microsoft YaHei", sans-serif')


def _cw(text: str) -> float:
    """Approximate character width in em: CJK=1.0, ASCII=0.6."""
    return sum(1.0 if ord(c) > 127 else 0.6 for c in text)


def svg() -> str:
    W, H = 960, 580
    lines: list[str] = []

    def _(s: str):
        lines.append(s)

    # ── SVG header ──
    _('<svg xmlns="http://www.w3.org/2000/svg" '
      f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    _(f'  <style>text {{ font-family: {FONT}; }}</style>')

    # ── defs: arrow markers ──
    _('  <defs>')
    for mid, col in [("a-blue", BLUE_STROKE), ("a-purple", PURPLE_STROKE),
                     ("a-green", GREEN_STROKE), ("a-orange", ORANGE_STROKE),
                     ("a-gray", GRAY_STROKE)]:
        _(f'    <marker id="{mid}" markerWidth="10" markerHeight="7" '
          f'refX="9" refY="3.5" orient="auto">')
        _(f'      <polygon points="0 0,10 3.5,0 7" fill="{col}"/>')
        _('    </marker>')
    _('  </defs>')

    # ── white background ──
    _(f'  <rect width="{W}" height="{H}" fill="#ffffff"/>')

    # ──────────────────────────────────────────────────────────────
    # Helper to draw a rounded-rect node (white fill, coloured stroke)
    # ──────────────────────────────────────────────────────────────
    def node(x, y, w, h, label, stroke=GRAY_STROKE, fill="#ffffff",
             font_size=14, bold=True, text_col="#111827"):
        fw = ' font-weight="600"' if bold else ''
        tx, ty = int(x + w / 2), int(y + h / 2 + 5)
        _(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
          f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        _(f'  <text x="{tx}" y="{ty}" text-anchor="middle" '
          f'font-size="{font_size}px"{fw} fill="{text_col}">{label}</text>')

    # ──────────────────────────────────────────────────────────────
    # Helper: L-shaped polyline (horizontal-then-vertical or vice-versa)
    # avoids crossing any node rectangle.
    # ──────────────────────────────────────────────────────────────
    def lline(pts, color=GRAY_STROKE, marker="a-gray", dash="",
              sw=1.8):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        ps = " ".join(f"{int(x)},{int(y)}" for x, y in pts)
        _(f'  <polyline points="{ps}" fill="none" stroke="{color}" '
          f'stroke-width="{sw}"{d} marker-end="url(#{marker})"/>')

    def edge_label(cx, cy, text, color="#6b7280", fs=12):
        """Place a label at center (cx, cy). Rect and text offsets are fixed."""
        cx, cy = int(cx), int(cy)
        tw = int(_cw(text) * fs + 8)
        rx = cx - tw // 2
        _(f'  <rect x="{rx}" y="{cy - 9}" width="{tw}" height="18" '
          f'rx="2" fill="#ffffff" opacity="0.94"/>')
        _(f'  <text x="{cx}" y="{cy + 4}" text-anchor="middle" '
          f'font-size="{fs}px" font-weight="600" fill="{color}">{text}</text>')

    # ── Layout constants ──────────────────────────────────────────
    # Left column (user-facing)
    LX, LW, LH = 60, 150, 55
    # Middle column (services)
    MX, MW, MH = 320, 170, 55
    # Right column (storage)
    RX, RW, RH = 620, 170, 48

    # ── Row Y positions ──────────────────────────────────────────
    Y1 = 40    # user upload
    Y2 = 120   # batch upload
    YM = 180   # FileService (centred vertically between uploads and storage)
    YS_OPT = 50   # /pictures/opt/
    YS_SAR = 120  # /pictures/sar/
    YS_TMP = 190  # uploads/temp/
    YT = 310   # TaskSimulator
    YR_RES = 300  # /pictures/result/
    YR_HM  = 370  # /pictures/heatmap/
    YC = 440   # user client

    # ── Nodes ─────────────────────────────────────────────────────
    # User/frontend (blue)
    node(LX, Y1, LW, LH, "用户上传", stroke=BLUE_STROKE)
    node(LX, Y2, LW, LH, "批量上传", stroke=BLUE_STROKE)
    node(LX, YC, LW, LH, "用户客户端", stroke=BLUE_STROKE)

    # Business/backend (purple)
    node(MX, YM, MW, MH, "FileService", stroke=PURPLE_STROKE)
    node(MX, YT, MW, MH, "TaskSimulator", stroke=PURPLE_STROKE)

    # Data/storage (green)
    node(RX, YS_OPT, RW, RH, "/pictures/opt/", stroke=GREEN_STROKE)
    node(RX, YS_SAR, RW, RH, "/pictures/sar/", stroke=GREEN_STROKE)
    node(RX, YS_TMP, RW, RH, "uploads/temp/", stroke=GREEN_STROKE)
    node(RX, YR_RES, RW, RH, "/pictures/result/", stroke=GREEN_STROKE)
    node(RX, YR_HM,  RW, RH, "/pictures/heatmap/", stroke=GREEN_STROKE)

    # ── Connections ───────────────────────────────────────────────
    # user upload -> FileService (L-shape: go right, then down)
    lline([(LX + LW, Y1 + LH // 2), (MX - 20, Y1 + LH // 2),
           (MX - 20, YM + MH // 2), (MX, YM + MH // 2)],
          color=GRAY_STROKE, marker="a-gray")

    # batch upload -> FileService
    lline([(LX + LW, Y2 + LH // 2), (MX - 30, Y2 + LH // 2),
           (MX - 30, YM + MH // 2), (MX, YM + MH // 2)],
          color=GRAY_STROKE, marker="a-gray")

    # FileService -> /pictures/opt/  (WebP)
    lline([(MX + MW, YM + MH // 2 - 10), (MX + MW + 40, YM + MH // 2 - 10),
           (MX + MW + 40, YS_OPT + RH // 2), (RX, YS_OPT + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(530, 172, "WebP", color=ORANGE_STROKE)

    # FileService -> /pictures/sar/  (WebP)
    lline([(MX + MW, YM + MH // 2), (MX + MW + 50, YM + MH // 2),
           (MX + MW + 50, YS_SAR + RH // 2), (RX, YS_SAR + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(540, 204, "WebP", color=ORANGE_STROKE)

    # FileService -> uploads/temp/  (ZIP for batch)
    lline([(MX + MW, YM + MH // 2 + 10), (MX + MW + 60, YM + MH // 2 + 10),
           (MX + MW + 60, YS_TMP + RH // 2), (RX, YS_TMP + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(550, 214, "ZIP", color=ORANGE_STROKE)

    # FileService -> TaskSimulator (read, vertical)
    lline([(MX + MW // 2, YM + MH), (MX + MW // 2, YT)],
          color=GRAY_STROKE, marker="a-gray")
    edge_label(435, 271, "读取", color=GRAY_STROKE)

    # TaskSimulator -> /pictures/result/ (mask)
    lline([(MX + MW, YT + MH // 2 - 10), (MX + MW + 40, YT + MH // 2 - 10),
           (MX + MW + 40, YR_RES + RH // 2), (RX, YR_RES + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(530, 322, "掩码", color=ORANGE_STROKE)

    # TaskSimulator -> /pictures/heatmap/
    lline([(MX + MW, YT + MH // 2 + 10), (MX + MW + 50, YT + MH // 2 + 10),
           (MX + MW + 50, YR_HM + RH // 2), (RX, YR_HM + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(540, 364, "热力图", color=ORANGE_STROKE)

    # User client -> TaskSimulator (static resource mapping, dashed)
    lline([(LX + LW, YC + LH // 2), (MX - 20, YC + LH // 2),
           (MX - 20, YT + MH // 2), (MX, YT + MH // 2)],
          color=PURPLE_STROKE, marker="a-purple", dash="6 3")
    edge_label(270, 402, "静态资源映射", color=PURPLE_STROKE)

    # User client -> storage (access via /pictures/**)
    lline([(LX + LW // 2, YC), (LX + LW // 2, YC - 30),
           (RX + RW // 2, YC - 30), (RX + RW // 2, YR_HM + RH)],
          color=GREEN_STROKE, marker="a-green", dash="4 2")
    edge_label(420, 412, "/pictures/**", color=GREEN_STROKE)

    # ── Legend (bottom-right) ─────────────────────────────────────
    LX_LEG, LY_LEG = W - 210, H - 130
    _(f'  <g transform="translate({LX_LEG},{LY_LEG})">')
    _('    <rect x="0" y="0" width="195" height="120" rx="6" '
      'fill="#ffffff" stroke="#d1d5db" stroke-width="1"/>')
    _('    <text x="12" y="22" fill="#374151" font-size="13px" '
      'font-weight="600">图例</text>')
    # items
    items = [
        ("a-orange", ORANGE_STROKE, "", "数据写入 / 读取"),
        ("a-gray",   GRAY_STROKE,  "", "控制流"),
        ("a-purple", PURPLE_STROKE, "6 3", "静态资源映射"),
        ("a-green",  GREEN_STROKE,  "4 2", "/pictures/** 访问"),
    ]
    for i, (mid, col, dash, label) in enumerate(items):
        y = 42 + i * 22
        d = f' stroke-dasharray="{dash}"' if dash else ''
        _(f'    <line x1="12" y1="{y}" x2="44" y2="{y}" stroke="{col}" '
          f'stroke-width="1.8"{d} marker-end="url(#{mid})"/>')
        _(f'    <text x="52" y="{y + 4}" fill="#6b7280" '
          f'font-size="12px">{label}</text>')
    _('  </g>')

    _('</svg>')
    return "\n".join(lines)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    content = svg()
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated {OUT_FILE} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
