#!/usr/bin/env python3
"""生成审查标记流程图 SVG — 图5.7

配色规范：
  - 管理端/管理员 = 灰色系 (#5a5a5a)
  - 前端/接口     = 蓝色系 (#2563eb)
  - 业务/后端     = 紫色系 (#722ed1)
  - 数据/存储     = 绿色系 (#15803d)
"""

import os

# ---------------------------------------------------------------------------
# 路径
# ---------------------------------------------------------------------------
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "diagrams")
OUT_FILE = os.path.join(OUT_DIR, "review_mark_flow.svg")

# ---------------------------------------------------------------------------
# 色彩 / 字体
# ---------------------------------------------------------------------------
WHITE = "#ffffff"
GRAY = "#5a5a5a"
BLUE = "#2563eb"
PURPLE = "#722ed1"
GREEN = "#15803d"
ORANGE = "#d97706"
TEXT = "#111827"
SUB_TEXT = "#4b5563"

FONT = ('"Helvetica Neue", Helvetica, Arial, '
        '"PingFang SC", "Microsoft YaHei", sans-serif')

# ---------------------------------------------------------------------------
# SVG 画布
# ---------------------------------------------------------------------------
W, H = 960, 660


def _mk() -> list[str]:
    """构建 SVG 内容行列表。"""
    p: list[str] = []

    # ── 头部 ──
    p.append(f'<svg xmlns="http://www.w3.org/2000/svg" '
             f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    p.append(f'  <style>text {{ font-family: {FONT}; }}</style>')
    p.append('  <defs>')
    for mid, color in [("a-gray", GRAY), ("a-blue", BLUE),
                        ("a-purple", PURPLE), ("a-green", GREEN),
                        ("a-orange", ORANGE)]:
        p.append(f'    <marker id="{mid}" viewBox="0 0 10 7" '
                 f'refX="9" refY="3.5" markerWidth="10" markerHeight="7" '
                 f'orient="auto">')
        p.append(f'      <path d="M0,0 L10,3.5 L0,7 Z" fill="{color}"/>')
        p.append('    </marker>')
    p.append('  </defs>')

    # ── 白色背景 ──
    p.append(f'  <rect width="{W}" height="{H}" fill="{WHITE}"/>')

    # ── 泳道背景 ──
    p.append('  <!-- 管理端泳道 -->')
    p.append(f'  <rect x="40" y="40" width="880" height="310" rx="8" '
             f'fill="#f9fafb" stroke="#d1d5db" stroke-width="1" '
             f'stroke-dasharray="6,3"/>')
    p.append(f'  <text x="56" y="62" fill="{GRAY}" font-size="14" '
             f'font-weight="600">管理端</text>')

    p.append('  <!-- 业务层泳道 -->')
    p.append(f'  <rect x="40" y="375" width="880" height="255" rx="8" '
             f'fill="#faf5ff" stroke="#d3adf7" stroke-width="1" '
             f'stroke-dasharray="6,3"/>')
    p.append(f'  <text x="56" y="397" fill="{PURPLE}" font-size="14" '
             f'font-weight="600">业务层</text>')

    # ── 连线（先画，节点覆盖） ──
    p.append('')
    p.append('  <!-- ================= 连线 ================= -->')

    def line(x1, y1, x2, y2, color=GRAY, marker="a-gray", dash=False):
        da = ' stroke-dasharray="6,4"' if dash else ""
        p.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                 f'stroke="{color}" stroke-width="1.5"{da} '
                 f'marker-end="url(#{marker})"/>')

    def poly(pts, color=GRAY, marker="a-gray", dash=False):
        da = ' stroke-dasharray="6,4"' if dash else ""
        s = " ".join(f"{x},{y}" for x, y in pts)
        p.append(f'  <polyline points="{s}" fill="none" '
                 f'stroke="{color}" stroke-width="1.5"{da} '
                 f'marker-end="url(#{marker})"/>')

    def label(x, y, text, color=GRAY, size=12):
        p.append(f'  <text x="{x}" y="{y}" fill="{color}" '
                 f'font-size="{size}">{text}</text>')

    # 1. 管理员登录 → 进入任务详情页
    line(190, 110, 225, 110)
    # 2. 进入任务详情页 → 审核检测结果
    line(370, 110, 405, 110)
    # 3. 审核检测结果 → 逐条比对影像
    line(595, 110, 630, 110)
    # 4. 逐条比对影像 → 有误？
    line(760, 110, 790, 110)
    # 5. 有误？ → 点击标记开关 (有误，L 形)
    poly([(840, 142.5), (840, 180), (690, 180), (690, 215)])
    label(856, 168, "有误")
    # 6. 有误？ → 下一条/完成 (无误)
    poly([(890, 110), (935, 110), (935, 232), (920, 232)])
    label(922, 100, "无误")
    # 7. 点击标记开关 → POST /admin/mark (跨泳道)
    poly([(690, 265), (690, 380), (640, 380), (640, 405)],
         color=BLUE, marker="a-blue")
    # 8. POST /admin/mark → 持久化标记记录
    poly([(615, 455), (615, 468), (545, 468), (545, 480)],
         color=PURPLE, marker="a-purple")
    # 9. 持久化标记记录 → task_detail_mark
    poly([(545, 540), (555, 540), (555, 565)],
         color=GREEN, marker="a-green")
    # 10. 持久化标记记录 → 标记管理页面
    line(440, 505, 310, 505, color=PURPLE, marker="a-purple")
    # 11. 持久化标记记录 → 可再次取消标记 (虚线循环)
    poly([(500, 480), (370, 480), (370, 265), (480, 265)], dash=True)
    label(355, 380, "取消标记", size=11)
    # 12. 可再次取消标记 → 审核检测结果 (虚线)
    poly([(480, 215), (500, 215), (500, 158)], dash=True)
    # 13. 批量勾选任务 → 批量标记操作
    line(140, 265, 140, 300)
    # 14. 批量标记操作 → POST /admin/mark
    poly([(210, 325), (210, 385), (570, 385), (570, 405)],
         color=BLUE, marker="a-blue")
    label(390, 378, "批量标记", color=BLUE)

    # ── 节点 ──
    p.append('')
    p.append('  <!-- ================= 节点 ================= -->')

    def rect_node(x, y, w, h, stroke, text, *, dash=False, bold=False,
                  sub=None, text_y=None):
        da = ' stroke-dasharray="6,4"' if dash else ""
        fw = ' font-weight="600"' if bold else ""
        p.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
                 f'fill="{WHITE}" stroke="{stroke}" stroke-width="1.5"'
                 f'{da}/>')
        ty = text_y if text_y is not None else y + h / 2 + 4
        p.append(f'  <text x="{x + w / 2}" y="{ty}" text-anchor="middle" '
                 f'fill="{TEXT}" font-size="13"{fw}>{text}</text>')
        if sub:
            for i, s in enumerate(sub):
                p.append(f'  <text x="{x + w / 2}" y="{ty + 20 + i * 18}" '
                         f'text-anchor="middle" fill="{SUB_TEXT}" '
                         f'font-size="11">{s}</text>')

    # 管理端 — Row 1
    rect_node(70, 85, 120, 50, GRAY, "管理员登录")
    rect_node(225, 85, 145, 50, GRAY, "进入任务详情页")

    # 审核检测结果（含子项）
    rect_node(405, 62, 190, 96, BLUE, "审核检测结果", bold=True,
              sub=["灾前影像  灾后影像", "变化掩码  热力图"], text_y=90)

    rect_node(630, 85, 130, 50, GRAY, "逐条比对影像")

    # 菱形：有误？
    p.append(f'  <polygon points="840,77.5 890,110 840,142.5 790,110" '
             f'fill="{WHITE}" stroke="{ORANGE}" stroke-width="1.5"/>')
    p.append(f'  <text x="840" y="114" text-anchor="middle" '
             f'fill="{TEXT}" font-size="13">有误？</text>')

    # 管理端 — Row 2
    rect_node(620, 215, 140, 50, GRAY, "点击标记开关")
    rect_node(400, 215, 160, 50, GRAY, "可再次取消标记", dash=True)
    rect_node(810, 210, 110, 45, GRAY, "下一条/完成", dash=True,
              text_y=237)
    rect_node(70, 215, 140, 50, GRAY, "批量勾选任务")

    # 管理端 — Row 3
    rect_node(70, 300, 140, 50, GRAY, "批量标记操作")

    # 业务层
    rect_node(530, 405, 170, 50, BLUE, "POST /admin/mark")
    rect_node(440, 480, 210, 60, PURPLE, "持久化标记记录", bold=True,
              sub=["→ task_detail_mark 表"], text_y=506)
    rect_node(100, 480, 210, 60, PURPLE, "标记管理页面", bold=True,
              sub=["查看 / 搜索 / 导出"], text_y=506)
    rect_node(460, 565, 190, 55, GREEN, "task_detail_mark", bold=True,
              sub=["标记记录表"], text_y=588)

    # ── 图例（右下角） ──
    p.append('')
    p.append('  <!-- ================= 图例 ================= -->')
    p.append('  <g transform="translate(740,510)">')
    p.append(f'    <rect x="0" y="0" width="180" height="125" rx="6" '
             f'fill="{WHITE}" stroke="#d1d5db" stroke-width="1"/>')
    p.append('    <text x="12" y="20" fill="#374151" font-size="13" '
             'font-weight="600">图例</text>')
    legend_items = [
        (GRAY, "管理端操作"),
        (BLUE, "前端接口"),
        (PURPLE, "业务层处理"),
        (GREEN, "数据存储"),
    ]
    for i, (color, text) in enumerate(legend_items):
        yy = 32 + i * 22
        p.append(f'    <rect x="12" y="{yy}" width="24" height="14" rx="3" '
                 f'fill="{WHITE}" stroke="{color}" stroke-width="1.2"/>')
        p.append(f'    <text x="44" y="{yy + 12}" fill="#6b7280" '
                 f'font-size="12">{text}</text>')
    p.append('  </g>')

    p.append('</svg>')
    return p


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    svg = "\n".join(_mk())
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"SVG written to {OUT_FILE}")


if __name__ == "__main__":
    main()
