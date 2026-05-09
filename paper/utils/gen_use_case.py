#!/usr/bin/env python3
"""生成 系统功能需求用例图 SVG — 图4.2

UML用例图，左右对称布局：
  左侧：普通用户（蓝色系）+ 6个用例椭圆
  右侧：系统管理员（灰色系）+ 8个用例椭圆
  L形折线连接，避免穿过节点
  图例在右下方
"""

from pathlib import Path

OUTPUT = Path(__file__).resolve().parent.parent / "output" / "diagrams" / "use_case.svg"

# ── 色板 ──────────────────────────────────────────────────────────────
# 用户/前端=蓝色系, 管理员=灰色系
COLOR_USER_BORDER = "#3b82f6"       # 蓝色边框
COLOR_USER_BG     = "#eff6ff"       # 浅蓝背景
COLOR_USER_TEXT   = "#1e3a8a"       # 深蓝文字
COLOR_USER_ACTOR  = "#dbeafe"       # 用户角色背景
COLOR_USER_ACTOR_S = "#3b82f6"      # 用户角色边框

COLOR_ADMIN_BORDER = "#6b7280"      # 灰色边框
COLOR_ADMIN_BG     = "#f3f4f6"      # 浅灰背景
COLOR_ADMIN_TEXT   = "#1f2937"       # 深灰文字
COLOR_ADMIN_ACTOR  = "#e5e7eb"      # 管理员角色背景
COLOR_ADMIN_ACTOR_S = "#6b7280"     # 管理员角色边框

COLOR_LINE  = "#9ca3af"             # 连线灰色
COLOR_LEGEND_BORDER = "#d1d5db"     # 图例边框

# ── 用例数据 ──────────────────────────────────────────────────────────
USER_USECASES = [
    "注册登录",
    "跨模态洪水变化检测",
    "批量检测",
    "任务历史查询",
    "检测结果下载",
    "API Key管理",
]

ADMIN_USECASES = [
    "管理员登录",
    "平台数据概览",
    "用户管理",
    "任务管理",
    "审查标记",
    "标记记录管理",
    "模型配置",
    "管理员管理",
]

# ── 布局常量 ──────────────────────────────────────────────────────────
W, H      = 1100, 620
ACTOR_W   = 80
ACTOR_H   = 56
RX        = 8                      # 节点圆角
ELLIPSE_RX = 80                    # 用例椭圆半长轴
ELLIPSE_RY = 24                    # 用例椭圆半短轴
ROW_SPACE = 58                     # 用例行间距
TOP       = 55                     # 第一个用例中心y坐标

# 左侧角色（普通用户）
L_ACTOR_CX = 110
L_ACTOR_CY = (TOP + TOP + (len(USER_USECASES) - 1) * ROW_SPACE) / 2   # 用例中心
L_USE_CX   = 330

# 右侧角色（系统管理员）
R_ACTOR_CX = 990
R_ACTOR_CY = (TOP + TOP + (len(ADMIN_USECASES) - 1) * ROW_SPACE) / 2
R_USE_CX   = 750

STROKE_W = 1.5

FONT = '"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Microsoft YaHei", sans-serif'


def _actor_block(cx: int, cy: int, label: str,
                 bg: str, stroke: str, text_fill: str = "#111827") -> str:
    """生成角色矩形+文字"""
    x = cx - ACTOR_W / 2
    y = cy - ACTOR_H / 2
    return (
        f'<rect x="{x}" y="{y}" width="{ACTOR_W}" height="{ACTOR_H}" '
        f'rx="{RX}" fill="{bg}" stroke="{stroke}" stroke-width="{STROKE_W}"/>\n'
        f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" '
        f'font-size="14" font-weight="600" fill="{text_fill}">{label}</text>'
    )


def _usecase_ellipse(cx: int, cy: int, label: str,
                     fill: str, stroke: str, text_fill: str) -> str:
    """生成用例椭圆+文字"""
    return (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{ELLIPSE_RX}" ry="{ELLIPSE_RY}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{STROKE_W}"/>\n'
        f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" '
        f'font-size="13" font-weight="600" fill="{text_fill}">{label}</text>'
    )


def _hline(x1: int, y1: int, x2: int, y2: int) -> str:
    """水平+垂直 L折线（始终水平优先，不穿过节点）"""
    if y1 == y2:
        # 纯水平
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLOR_LINE}" stroke-width="1.2"/>'
    # L折线：先水平再垂直
    mid_x = (x1 + x2) // 2
    return (
        f'<polyline points="{x1},{y1} {mid_x},{y1} {mid_x},{y2} {x2},{y2}" '
        f'fill="none" stroke="{COLOR_LINE}" stroke-width="1.2"/>'
    )


def _legend() -> str:
    """右下方图例"""
    lx, ly = 880, 480
    lw, lh = 195, 125
    lines = [
        (f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="6" '
         f'fill="#ffffff" stroke="{COLOR_LEGEND_BORDER}" stroke-width="1"/>'),
        f'<text x="{lx + 14}" y="{ly + 22}" font-size="13" font-weight="600" fill="#374151">图例</text>',
        # 用户角色
        f'<rect x="{lx + 14}" y="{ly + 38}" width="28" height="18" rx="4" fill="{COLOR_USER_ACTOR}" stroke="{COLOR_USER_ACTOR_S}" stroke-width="1"/>',
        f'<text x="{lx + 50}" y="{ly + 52}" font-size="12" fill="#6b7280">普通用户（蓝色系）</text>',
        # 管理员角色
        f'<rect x="{lx + 14}" y="{ly + 64}" width="28" height="18" rx="4" fill="{COLOR_ADMIN_ACTOR}" stroke="{COLOR_ADMIN_ACTOR_S}" stroke-width="1"/>',
        f'<text x="{lx + 50}" y="{ly + 78}" font-size="12" fill="#6b7280">系统管理员（灰色系）</text>',
        # 用例椭圆
        f'<ellipse cx="{lx + 28}" cy="{ly + 102}" rx="14" ry="8" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>',
        f'<text x="{lx + 50}" y="{ly + 106}" font-size="12" fill="#6b7280">功能用例</text>',
        # 连线
        f'<line x1="{lx + 14}" y1="{ly + 118}" x2="{lx + 44}" y2="{ly + 118}" stroke="{COLOR_LINE}" stroke-width="1.2"/>',
        f'<text x="{lx + 50}" y="{ly + 122}" font-size="12" fill="#6b7280">关联</text>',
    ]
    return "\n".join(lines)


def build_svg() -> str:
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']

    # 样式
    parts.append('  <style>')
    parts.append(f'    text {{ font-family: {FONT}; }}')
    parts.append('  </style>')

    # 白色背景
    parts.append(f'  <rect width="{W}" height="{H}" fill="#ffffff"/>')

    # ── 左侧：普通用户 ──────────────────────────────────────────────
    parts.append('  <!-- 普通用户角色 -->')
    parts.append('  ' + _actor_block(
        L_ACTOR_CX, L_ACTOR_CY, "普通用户",
        COLOR_USER_ACTOR, COLOR_USER_ACTOR_S))

    for i, label in enumerate(USER_USECASES):
        cy = TOP + i * ROW_SPACE
        parts.append(f'  <!-- 用户用例: {label} -->')
        parts.append('  ' + _usecase_ellipse(
            L_USE_CX, cy, label,
            COLOR_USER_BG, COLOR_USER_BORDER, COLOR_USER_TEXT))
        # 连线：角色右侧 → 椭圆左侧
        line_x1 = int(L_ACTOR_CX + ACTOR_W / 2)
        line_x2 = int(L_USE_CX - ELLIPSE_RX)
        parts.append('  ' + _hline(line_x1, int(L_ACTOR_CY), line_x2, cy))

    # ── 右侧：系统管理员 ────────────────────────────────────────────
    parts.append('  <!-- 系统管理员角色 -->')
    parts.append('  ' + _actor_block(
        R_ACTOR_CX, R_ACTOR_CY, "系统管理员",
        COLOR_ADMIN_ACTOR, COLOR_ADMIN_ACTOR_S, "#111827"))

    for i, label in enumerate(ADMIN_USECASES):
        cy = TOP + i * ROW_SPACE
        parts.append(f'  <!-- 管理员用例: {label} -->')
        parts.append('  ' + _usecase_ellipse(
            R_USE_CX, cy, label,
            COLOR_ADMIN_BG, COLOR_ADMIN_BORDER, COLOR_ADMIN_TEXT))
        # 连线：角色左侧 → 椭圆右侧
        line_x1 = int(R_ACTOR_CX - ACTOR_W / 2)
        line_x2 = int(R_USE_CX + ELLIPSE_RX)
        parts.append('  ' + _hline(line_x1, int(R_ACTOR_CY), line_x2, cy))

    # ── 图例 ─────────────────────────────────────────────────────────
    parts.append('  <!-- 图例 -->')
    parts.append('  ' + _legend())

    parts.append('</svg>')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    svg = build_svg()
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"Generated: {OUTPUT}")
    print(f"  Canvas: {W}x{H}")
    print(f"  User use-cases: {len(USER_USECASES)}")
    print(f"  Admin use-cases: {len(ADMIN_USECASES)}")
