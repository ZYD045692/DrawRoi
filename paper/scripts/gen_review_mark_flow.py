#!/usr/bin/env python3
"""生成审查标记流程图 SVG — 图5.7 (布局优化版)

配色规范：
  - 管理端/管理员 = 灰色系 (#5a5a5a)
  - 前端/接口     = 蓝色系 (#2563eb)
  - 业务/后端     = 紫色系 (#722ed1)
  - 数据/存储     = 绿色系 (#15803d)
"""

import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "diagrams")
OUT_FILE = os.path.join(OUT_DIR, "review_mark_flow.svg")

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

W, H = 960, 670


def _mk() -> list[str]:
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

    # ── 背景 ──
    p.append(f'  <rect width="{W}" height="{H}" fill="{WHITE}"/>')

    # ── 泳道背景 ──
    p.append('  <!-- 管理端泳道 -->')
    p.append(f'  <rect x="40" y="3" width="880" height="337" rx="8" '
             f'fill="#f9fafb" stroke="#d1d5db" stroke-width="1" '
             f'stroke-dasharray="6,3"/>')
    p.append(f'  <text x="56" y="25" fill="{GRAY}" font-size="14" '
             f'font-weight="600">管理端</text>')

    p.append('  <!-- 业务层泳道 -->')
    p.append(f'  <rect x="40" y="380" width="880" height="287" rx="8" '
             f'fill="#faf5ff" stroke="#d3adf7" stroke-width="1" '
             f'stroke-dasharray="6,3"/>')
    p.append(f'  <text x="56" y="402" fill="{PURPLE}" font-size="14" '
             f'font-weight="600">业务层</text>')

    # ── 连线 ──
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

    def text(x, y, content, color=GRAY, size=12):
        p.append(f'  <text x="{x}" y="{y}" fill="{color}" '
                 f'font-size="{size}">{content}</text>')

    # ── Row 1 主线 ──
    line(190, 110, 230, 110)                        # 管理员登录 → 进入任务详情页
    line(370, 110, 410, 110)                        # 进入任务详情页 → 审核检测结果
    line(570, 110, 610, 110)                        # 审核检测结果 → 逐条比对影像
    line(740, 110, 780, 110)                        # 逐条比对影像 → 有误？

    # 进入任务详情页 → 批量勾选任务
    poly([(300, 135), (300, 180), (130, 180), (130, 220)])

    # 有误？分支
    poly([(830, 140), (830, 180), (675, 180), (675, 245)])   # → 点击标记开关
    text(812, 162, "是")
    poly([(880, 110), (905, 110), (905, 245), (890, 245)])     # → 上一条/下一条 (右→下→左)
    text(885, 100, "否")

    # ── 标记后提交（跨泳道）──
    poly([(675, 270), (675, 360), (495, 360), (495, 410)],
         color=BLUE, marker="a-blue")

    # ── 批量标记路线 ──
    line(190, 245, 230, 245)                                      # 勾选 → 操作
    poly([(295, 270), (295, 360), (495, 360), (495, 410)],
         color=BLUE, marker="a-blue")
    text(470, 352, "批量标记", BLUE, 12)

    # ── 业务层内部 ──
    line(495, 460, 495, 500, color=PURPLE, marker="a-purple")    # POST → 持久化
    line(495, 550, 495, 590, color=GREEN, marker="a-green")      # 持久化 → DB
    line(390, 525, 310, 525, color=PURPLE, marker="a-purple")    # 持久化 → 管理页面

    # ── 取消标记循环（虚线）──
    line(610, 245, 570, 245, dash=True)                           # 点击开关 → 可再次取消
    line(490, 220, 490, 155, dash=True)                           # 可再次取消 → 审核检测
    text(500, 190, "取消标记", size=11)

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
    rect_node(230, 85, 140, 50, GRAY, "进入任务详情页")
    rect_node(410, 65, 160, 90, BLUE, "审核检测结果", bold=True,
              sub=["灾前影像  灾后影像", "变化掩码  热力图"], text_y=90)
    rect_node(610, 85, 130, 50, GRAY, "逐条比对影像")

    # 菱形：有误？
    p.append(f'  <polygon points="830,80 880,110 830,140 780,110" '
             f'fill="{WHITE}" stroke="{ORANGE}" stroke-width="1.5"/>')
    p.append(f'  <text x="830" y="114" text-anchor="middle" '
             f'fill="{TEXT}" font-size="13">是否有误</text>')

    # 管理端 — Row 2
    rect_node(70, 220, 120, 50, GRAY, "批量勾选任务")
    rect_node(230, 220, 130, 50, GRAY, "批量标记操作")
    rect_node(410, 220, 160, 50, GRAY, "可再次取消标记", dash=True)
    rect_node(610, 220, 130, 50, GRAY, "点击标记开关")
    rect_node(780, 220, 110, 50, GRAY, "上一条/下一条", dash=True)

    # 业务层
    rect_node(410, 410, 170, 50, BLUE, "POST /admin/mark")
    rect_node(390, 500, 210, 50, PURPLE, "持久化标记记录", bold=True)
    rect_node(100, 500, 210, 60, PURPLE, "标记管理页面", bold=True,
              sub=["查看 / 搜索 / 导出"], text_y=526)
    rect_node(410, 590, 170, 55, GREEN, "task_detail_mark", bold=True,
              sub=["标记记录表"], text_y=618)

    # ── 图例 ──
    p.append('')
    p.append('  <!-- ================= 图例 ================= -->')
    p.append('  <g transform="translate(730,490)">')
    p.append(f'    <rect x="0" y="0" width="180" height="147" rx="6" '
             f'fill="{WHITE}" stroke="#d1d5db" stroke-width="1"/>')
    p.append('    <text x="12" y="20" fill="#374151" font-size="13" '
             'font-weight="600">图例</text>')
    legend_items = [
        (GRAY, "管理端操作"),
        (BLUE, "前端接口"),
        (PURPLE, "业务层处理"),
        (GREEN, "数据存储"),
        (ORANGE, "判断分支"),
    ]
    for i, (c, t) in enumerate(legend_items):
        yy = 32 + i * 22
        p.append(f'    <rect x="12" y="{yy}" width="24" height="14" rx="3" '
                 f'fill="{WHITE}" stroke="{c}" stroke-width="1.2"/>')
        p.append(f'    <text x="44" y="{yy + 12}" fill="#6b7280" '
                 f'font-size="12">{t}</text>')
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
