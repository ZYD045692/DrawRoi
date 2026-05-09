#!/usr/bin/env python3
"""生成 图5.6 批量检测流程图 SVG"""

import os

OUTPUT = os.path.join(os.path.dirname(__file__), "..", "output", "diagrams", "batch_detection_flow.svg")

# ── 配色 ──
BLUE   = "#2563eb"   # 用户/前端
PURPLE = "#7c3aed"   # 业务/后端
ORANGE = "#d97706"   # 模型/推理
GRAY   = "#6b7280"   # 管理员/通用
GRAY_BG = "#f9fafb"
TEXT   = "#111827"

FONT = '"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Microsoft YaHei", sans-serif'

# ── 节点定义 ──
# (x, y, w, h, text, stroke_color, bg_color, category)
# category 用于图例分组
NODES = [
    # 用户操作
    (300, 50,  300, 44, "上传包含 A/(灾前) B/(灾后) 的 ZIP",       BLUE,   "#ffffff", "用户"),
    # 业务层处理
    (300, 130, 300, 44, "后端解压并校验目录结构",                   PURPLE, "#ffffff", "业务层"),
    (300, 210, 300, 44, "按文件名一一配对影像",                     PURPLE, "#ffffff", "业务层"),
    (300, 290, 300, 44, "为每对影像创建明细记录",                   PURPLE, "#ffffff", "业务层"),
    (300, 370, 300, 44, "按 batch_size 分批打包为临时 ZIP",         PURPLE, "#ffffff", "业务层"),
    # 发送至模型层
    (300, 450, 300, 44, "发送至模型服务层",                         PURPLE, "#ffffff", "业务层"),
    # 模型层
    (300, 530, 300, 44, "模型一次性前向传播整批影像",               ORANGE, "#ffffff", "模型层"),
    # 业务层回传处理
    (300, 610, 300, 44, "返回结果 ZIP 并解压",                     PURPLE, "#ffffff", "业务层"),
    (300, 690, 300, 44, "逐条更新明细状态与进度",                   PURPLE, "#ffffff", "业务层"),
    (300, 770, 300, 44, "全部完成后更新主任务状态",                 PURPLE, "#ffffff", "业务层"),
]

# ── 旁注节点 ──
SIDENOTE = (680, 520, 200, 56, "单个失败不影响\n同批次其他明细")

# ── 连线 ──
# 每条连线: (x1, y1, x2, y2, color, dashed)
# 使用 L 形折线: 先垂直再水平，或直接垂直
CONNECTIONS = [
    # 主流程：全部垂直连线
    (450, 94,  450, 130, GRAY, False),   # 上传 -> 解压
    (450, 174, 450, 210, GRAY, False),   # 解压 -> 配对
    (450, 254, 450, 290, GRAY, False),   # 配对 -> 明细
    (450, 334, 450, 370, GRAY, False),   # 明细 -> 分批
    (450, 414, 450, 450, GRAY, False),   # 分批 -> 发送
    (450, 494, 450, 530, GRAY, False),   # 发送 -> 模型推理
    (450, 574, 450, 610, GRAY, False),   # 模型 -> 返回结果
    (450, 654, 450, 690, GRAY, False),   # 返回 -> 更新明细
    (450, 734, 450, 770, GRAY, False),   # 更新明细 -> 更新主任务
    # 旁注：L形折线从"模型推理"右侧到旁注左侧
    (600, 552, 680, 552, GRAY, True),
]

# ── 连线标签 ──
LINE_LABELS = [
    # (x, y, text, color)
]


def build_svg():
    W, H = 960, 870
    lines = []
    a = lines.append

    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    a(f'  <style>')
    a(f'    text {{ font-family: {FONT}; }}')
    a(f'  </style>')

    # defs: 箭头标记
    a('  <defs>')
    for name, color in [("arrow-gray", GRAY), ("arrow-purple", PURPLE), ("arrow-orange", ORANGE), ("arrow-blue", BLUE)]:
        a(f'    <marker id="{name}" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">')
        a(f'      <polygon points="0 0,10 3.5,0 7" fill="{color}" />')
        a(f'    </marker>')
    a('  </defs>')

    # 背景
    a(f'  <rect width="{W}" height="{H}" fill="#ffffff" />')

    # 节点
    for (x, y, w, h, text, stroke, bg, _cat) in NODES:
        a(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{bg}" stroke="{stroke}" stroke-width="1.5" />')
        # 居中文字
        a(f'  <text x="{x + w/2}" y="{y + h/2 + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{TEXT}">{text}</text>')

    # 旁注节点
    sx, sy, sw, sh, stxt = SIDENOTE
    a(f'  <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="6" fill="{GRAY_BG}" stroke="{GRAY}" stroke-width="1.5" />')
    for i, line in enumerate(stxt.split("\n")):
        fs = 13 if i == 0 else 12
        fw = "600" if i == 0 else "500"
        fc = TEXT if i == 0 else GRAY
        a(f'  <text x="{sx + sw/2}" y="{sy + 22 + i * 20}" text-anchor="middle" font-size="{fs}" font-weight="{fw}" fill="{fc}">{line}</text>')

    # 连线
    for (x1, y1, x2, y2, color, dashed) in CONNECTIONS:
        dash = ' stroke-dasharray="4 2"' if dashed else ""
        # 选择对应的箭头
        marker = {
            GRAY: "arrow-gray",
            PURPLE: "arrow-purple",
            ORANGE: "arrow-orange",
            BLUE: "arrow-blue",
        }.get(color, "arrow-gray")
        a(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.2"{dash} marker-end="url(#{marker})" />')

    # 连线标签
    for (lx, ly, lt, lc) in LINE_LABELS:
        a(f'  <text x="{lx}" y="{ly}" text-anchor="middle" fill="{lc}" font-size="12">{lt}</text>')

    # ── 图例 ── (右下方)
    lx, ly = 700, 740
    lw, lh = 220, 110
    a(f'  <g transform="translate({lx},{ly})">')
    a(f'    <rect x="0" y="0" width="{lw}" height="{lh}" rx="6" fill="#ffffff" stroke="#d1d5db" stroke-width="1" />')
    a(f'    <text x="12" y="22" fill="{TEXT}" font-size="13" font-weight="600">图例</text>')
    # 用户/前端
    a(f'    <rect x="12" y="34" width="16" height="12" rx="3" fill="#ffffff" stroke="{BLUE}" stroke-width="1.5" />')
    a(f'    <text x="34" y="44" fill="{GRAY}" font-size="12">用户/前端操作</text>')
    # 业务层
    a(f'    <rect x="12" y="54" width="16" height="12" rx="3" fill="#ffffff" stroke="{PURPLE}" stroke-width="1.5" />')
    a(f'    <text x="34" y="64" fill="{GRAY}" font-size="12">业务层处理</text>')
    # 模型层
    a(f'    <rect x="12" y="74" width="16" height="12" rx="3" fill="#ffffff" stroke="{ORANGE}" stroke-width="1.5" />')
    a(f'    <text x="34" y="84" fill="{GRAY}" font-size="12">模型服务层</text>')
    # 旁注虚线
    a(f'    <line x1="12" y1="98" x2="28" y2="98" stroke="{GRAY}" stroke-width="1.2" stroke-dasharray="4 2" />')
    a(f'    <text x="34" y="102" fill="{GRAY}" font-size="12">备注说明</text>')
    a(f'  </g>')

    a('</svg>')
    return "\n".join(lines)


def main():
    svg = build_svg()
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated: {OUTPUT}")


if __name__ == "__main__":
    main()
