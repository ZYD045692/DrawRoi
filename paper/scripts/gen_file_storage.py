#!/usr/bin/env python3
"""Generate file_storage.svg — 图5.1 文件存储数据流图

Corrected flow:
  user/batch upload -> TaskService (orchestrator)
    -> FileService (WebP conversion) -> /pictures/opt/, /pictures/sar/
    -> uploads/temp/ (ZIP extraction, batch only)
    -> TaskSimulator (trigger inference)
  TaskSimulator reads preprocessed images, writes masks & heatmaps to result dirs.
  User client accesses all stored files via /pictures/** static resource mapping.
"""

import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "diagrams")
OUT_FILE = os.path.join(OUT_DIR, "file_storage.svg")

# ── Colour palette ───────────────────────────────────────────────
BLUE_STROKE   = "#3b82f6"   # user / frontend
PURPLE_STROKE = "#7c3aed"   # business / backend
GREEN_STROKE  = "#22c55e"   # data / storage
ORANGE_STROKE = "#f59e0b"   # data write / read
GRAY_STROKE   = "#6b7280"   # control flow

FONT = ('"Helvetica Neue", Helvetica, Arial, '
        '"PingFang SC", "Microsoft YaHei", sans-serif')


def _cw(text: str) -> float:
    """Approximate character width in em: CJK=1.0, ASCII=0.6."""
    return sum(1.0 if ord(c) > 127 else 0.6 for c in text)


def svg() -> str:
    W, H = 960, 640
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

    # ── Helpers ────────────────────────────────────────────────────
    def node(x, y, w, h, label, stroke=GRAY_STROKE, fill="#ffffff",
             font_size=14, bold=True, text_col="#111827"):
        fw = ' font-weight="600"' if bold else ''
        tx, ty = int(x + w / 2), int(y + h / 2 + 5)
        _(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
          f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        _(f'  <text x="{tx}" y="{ty}" text-anchor="middle" '
          f'font-size="{font_size}px"{fw} fill="{text_col}">{label}</text>')

    def lline(pts, color=GRAY_STROKE, marker="a-gray", dash="", sw=1.8):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        ps = " ".join(f"{int(x)},{int(y)}" for x, y in pts)
        _(f'  <polyline points="{ps}" fill="none" stroke="{color}" '
          f'stroke-width="{sw}"{d} marker-end="url(#{marker})"/>')

    def edge_label(cx, cy, text, color="#6b7280", fs=12):
        cx, cy = int(cx), int(cy)
        tw = int(_cw(text) * fs + 8)
        rx = cx - tw // 2
        _(f'  <rect x="{rx}" y="{cy - 9}" width="{tw}" height="18" '
          f'rx="2" fill="#ffffff" opacity="0.94"/>')
        _(f'  <text x="{cx}" y="{cy + 4}" text-anchor="middle" '
          f'font-size="{fs}px" font-weight="600" fill="{color}">{text}</text>')

    # ── Layout constants ──────────────────────────────────────────
    LX, LW, LH = 50, 160, 55    # Left column (user-facing)
    MX, MW, MH = 320, 170, 55   # Middle column (services)
    RX, RW, RH = 600, 180, 48   # Right column (storage)

    # Y positions — 3 service nodes vertically stacked in middle
    Y_U1   = 40    # 用户上传
    Y_U2   = 125   # 批量上传
    Y_UC   = 510   # 用户客户端

    Y_TS   = 65    # TaskService (top)
    Y_FS   = 220   # FileService (middle)
    Y_TSIM = 370   # TaskSimulator (bottom)

    Y_OPT  = 50    # /pictures/opt/
    Y_SAR  = 125   # /pictures/sar/
    Y_TMP  = 200   # uploads/temp/
    Y_RES  = 340   # /pictures/result/
    Y_HM   = 410   # /pictures/heatmap/

    # ── Nodes ─────────────────────────────────────────────────────
    # User/frontend (blue)
    node(LX, Y_U1, LW, LH, "用户上传", stroke=BLUE_STROKE)
    node(LX, Y_U2, LW, LH, "批量上传", stroke=BLUE_STROKE)
    node(LX, Y_UC, LW, LH, "用户客户端", stroke=BLUE_STROKE)

    # Business/backend (purple) — three nodes
    node(MX, Y_TS,   MW, MH, "TaskService", stroke=PURPLE_STROKE)
    node(MX, Y_FS,   MW, MH, "FileService", stroke=PURPLE_STROKE)
    node(MX, Y_TSIM, MW, MH, "TaskSimulator", stroke=PURPLE_STROKE)

    # Data/storage (green)
    node(RX, Y_OPT, RW, RH, "/pictures/opt/", stroke=GREEN_STROKE)
    node(RX, Y_SAR, RW, RH, "/pictures/sar/", stroke=GREEN_STROKE)
    node(RX, Y_TMP, RW, RH, "uploads/temp/", stroke=GREEN_STROKE)
    node(RX, Y_RES, RW, RH, "/pictures/result/", stroke=GREEN_STROKE)
    node(RX, Y_HM,  RW, RH, "/pictures/heatmap/", stroke=GREEN_STROKE)

    # ── Connections ───────────────────────────────────────────────
    # Corner x-positions staggered to avoid parallel-line overlap:
    #   CX3=535  CX6=555  CX7=575  CX5=583  (even gaps ~15–20 px)

    # 1. 用户上传 → TaskService  (control)
    lline([(LX + LW, Y_U1 + LH // 2), (265, Y_U1 + LH // 2),
           (265, Y_TS + MH // 2), (MX, Y_TS + MH // 2)],
          color=GRAY_STROKE, marker="a-gray")

    # 2. 批量上传 → TaskService  (control)
    lline([(LX + LW, Y_U2 + LH // 2), (265, Y_U2 + LH // 2),
           (265, Y_TS + MH // 2), (MX, Y_TS + MH // 2)],
          color=GRAY_STROKE, marker="a-gray")

    # 3. TaskService → uploads/temp/  (ZIP extraction, batch path)
    CX3 = 535
    lline([(MX + MW, Y_TS + MH // 2 - 10), (CX3, Y_TS + MH // 2 - 10),
           (CX3, Y_TMP + RH // 2), (RX, Y_TMP + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(560, 150, "ZIP解压", color=ORANGE_STROKE)

    # 4. TaskService → FileService  (schedule file storage)
    lline([(MX + MW // 2, Y_TS + MH), (MX + MW // 2, Y_FS)],
          color=GRAY_STROKE, marker="a-gray")
    edge_label(420, 188, "调度存储", color=GRAY_STROKE)

    # 5. TaskService → TaskSimulator  (trigger inference, right-side route
    #    through gap between FileService bottom (275) and TSIM top (370).
    #    Exit TS right at y=70 — above all data-flow horizontals — to avoid
    #    crossing paths 3/6/7 verticals.)
    CX5 = 583
    GAP_Y = 330  # midway between FS bottom (275) and TSIM top (370)
    TS_EXIT_Y = Y_TS + 5  # 70 — near top of TS, above all data horizontals
    lline([(MX + MW, TS_EXIT_Y), (CX5, TS_EXIT_Y),
           (CX5, GAP_Y), (MX + MW // 2, GAP_Y), (MX + MW // 2, Y_TSIM)],
          color=GRAY_STROKE, marker="a-gray")
    edge_label(568, 200, "触发推理", color=GRAY_STROKE)

    # 6. FileService → /pictures/opt/  (WebP write)
    CX6 = 555
    lline([(MX + MW, Y_FS + MH // 2 - 10), (CX6, Y_FS + MH // 2 - 10),
           (CX6, Y_OPT + RH // 2), (RX, Y_OPT + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(573, 162, "WebP", color=ORANGE_STROKE)

    # 7. FileService → /pictures/sar/  (WebP write)
    CX7 = 575
    lline([(MX + MW, Y_FS + MH // 2 + 5), (CX7, Y_FS + MH // 2 + 5),
           (CX7, Y_SAR + RH // 2), (RX, Y_SAR + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(590, 190, "WebP", color=ORANGE_STROKE)

    # 8. TaskSimulator → /pictures/result/  (mask write)
    lline([(MX + MW, Y_TSIM + MH // 2 - 10), (CX6, Y_TSIM + MH // 2 - 10),
           (CX6, Y_RES + RH // 2), (RX, Y_RES + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(573, 375, "掩码", color=ORANGE_STROKE)

    # 9. TaskSimulator → /pictures/heatmap/  (heatmap write)
    lline([(MX + MW, Y_TSIM + MH // 2 + 5), (CX7, Y_TSIM + MH // 2 + 5),
           (CX7, Y_HM + RH // 2), (RX, Y_HM + RH // 2)],
          color=ORANGE_STROKE, marker="a-orange")
    edge_label(590, 418, "热力图", color=ORANGE_STROKE)

    # 10. 用户客户端 → storage nodes  (/pictures/** access, green dashed)
    lline([(LX + LW, Y_UC + LH // 2), (265, Y_UC + LH // 2),
           (265, 480), (RX + RW // 2, 480), (RX + RW // 2, Y_HM + RH)],
          color=GREEN_STROKE, marker="a-green", dash="5 3")
    edge_label(480, 485, "/pictures/** 资源访问", color=GREEN_STROKE)

    # ── Legend (bottom-right) ─────────────────────────────────────
    LX_LEG, LY_LEG = W - 220, H - 130
    _(f'  <g transform="translate({LX_LEG},{LY_LEG})">')
    _('    <rect x="0" y="0" width="205" height="95" rx="6" '
      'fill="#ffffff" stroke="#d1d5db" stroke-width="1"/>')
    _('    <text x="12" y="22" fill="#374151" font-size="13px" '
      'font-weight="600">图例</text>')
    items = [
        ("a-orange", ORANGE_STROKE, "",      "数据写入 / 读取"),
        ("a-gray",   GRAY_STROKE,  "",      "控制流"),
        ("a-green",  GREEN_STROKE,  "5 3",  "/pictures/** 访问"),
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
