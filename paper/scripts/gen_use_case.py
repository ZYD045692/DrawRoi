#!/usr/bin/env python3
"""生成 系统功能需求用例图 SVG — 图4.2

树状布局：
  顶部：跨模态洪水淹没范围变化检测系统
  左：普通用户 + 用例向左竖直展开
  右：系统管理员 + 用例向右竖直展开
"""

from pathlib import Path

OUTPUT = Path(__file__).resolve().parent.parent / "output" / "diagrams" / "use_case.svg"

# ── 色板 ──────────────────────────────────────────────────────────────
COLOR_ROOT_BG   = "#1e3a8a"
COLOR_ROOT_S    = "#1e40af"
COLOR_ROOT_TEXT = "#ffffff"

COLOR_USER_BG     = "#dbeafe"
COLOR_USER_S      = "#3b82f6"
COLOR_USER_TEXT   = "#111827"

COLOR_ADMIN_BG    = "#e5e7eb"
COLOR_ADMIN_S     = "#6b7280"
COLOR_ADMIN_TEXT  = "#111827"

COLOR_USER_CASE_BG = "#eff6ff"
COLOR_USER_CASE_S = "#3b82f6"
COLOR_USER_CASE_TEXT = "#1e3a8a"
COLOR_ADMIN_CASE_BG = "#f3f4f6"
COLOR_ADMIN_CASE_S= "#6b7280"
COLOR_ADMIN_CASE_TEXT = "#1f2937"

COLOR_LINE = "#9ca3af"

# ── 用例数据 ──────────────────────────────────────────────────────────
USER_USECASES = [
    "注册登录",
    "洪水检测",
    "批量洪水检测",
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
W, H = 1200, 720
RX = 8
STROKE_W = 1.5
MARGIN = 3  # 左右边距
FONT = '"Times New Roman", SimSun, serif'

# 根节点
ROOT_CX, ROOT_CY = W // 2, 300
ROOT_W, ROOT_H = 400, 46

# 角色节点
ROLE_W = 120
ROLE_H = 44
ROLE_CY = 360

L_ROLE_CX = 350       # 普通用户
R_ROLE_CX = 850       # 系统管理员

# 用例节点
CASE_W, CASE_H = 140, 34
CASE_VGAP = 70        # 用例竖直间距

# 用户用例向左竖直排列（角色左侧）
L_CASE_X = L_ROLE_CX - ROLE_W // 2 - CASE_W // 2 - 60   # 角色左侧
# 管理员用例向右竖直排列（角色右侧）
R_CASE_X = R_ROLE_CX + ROLE_W // 2 + CASE_W // 2 + 60   # 角色右侧

# 用例竖直居中对齐
USER_CASES_H = (len(USER_USECASES) - 1) * CASE_VGAP
ADMIN_CASES_H = (len(ADMIN_USECASES) - 1) * CASE_VGAP
L_CASE_Y0 = ROLE_CY - USER_CASES_H // 2
R_CASE_Y0 = ROLE_CY - ADMIN_CASES_H // 2


def _rect(cx: int, cy: int, w: int, h: int, rx: int,
          fill: str, stroke: str, label: str,
          font_size: int = 20, font_weight: str = "600",
          text_fill: str = "#374151") -> str:
    x, y = cx - w / 2, cy - h / 2
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{STROKE_W}"/>\n'
        f'<text x="{cx}" y="{cy + font_size * 0.35}" text-anchor="middle" '
        f'font-size="{font_size}" font-weight="{font_weight}" '
        f'fill="{text_fill}">{label}</text>'
    )


def build_svg() -> str:
    # 以管理员用例确定上下边界
    admin_top = R_CASE_Y0 - CASE_H // 2            # 管理员登录上边
    admin_bot = R_CASE_Y0 + (len(ADMIN_USECASES) - 1) * CASE_VGAP + CASE_H // 2  # 管理员管理下边
    offset = admin_top - MARGIN                       # 整体上移，留 MARGIN 上边距
    svg_h = admin_bot - admin_top + MARGIN * 2         # 内容高度 + 上下 MARGIN

    # 计算内容水平边界（左右 MARGIN）
    left = min(L_CASE_X - CASE_W // 2, L_ROLE_CX - ROLE_W // 2, ROOT_CX - ROOT_W // 2) - MARGIN
    right = max(R_CASE_X + CASE_W // 2, R_ROLE_CX + ROLE_W // 2, ROOT_CX + ROOT_W // 2) + MARGIN
    svg_w = right - left

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left} 0 {svg_w} {svg_h}" width="{svg_w}" height="{svg_h}">']
    parts.append(f'  <style>text {{ font-family: {FONT}; }}</style>')
    parts.append(f'  <rect width="{svg_w}" height="{svg_h}" fill="#ffffff"/>')
    parts.append(f'  <g transform="translate(0, {-offset})">')

    # ── 根节点 ─────────────────────────────────────────────────────
    parts.append('  ' + _rect(ROOT_CX, ROOT_CY, ROOT_W, ROOT_H, RX,
                               COLOR_ROOT_BG, COLOR_ROOT_S,
                               "跨模态洪水淹没范围变化检测系统",
                               font_size=22, font_weight="700", text_fill=COLOR_ROOT_TEXT))

    # 根 → 角色连线：竖直到角色水平线，再水平分叉
    parts.append(f'  <line x1="{ROOT_CX}" y1="{ROOT_CY + ROOT_H // 2}" x2="{ROOT_CX}" y2="{ROLE_CY}" stroke="{COLOR_LINE}" stroke-width="1.2"/>')
    parts.append(f'  <line x1="{L_ROLE_CX}" y1="{ROLE_CY}" x2="{R_ROLE_CX}" y2="{ROLE_CY}" stroke="{COLOR_LINE}" stroke-width="1.2"/>')

    # ── 普通用户 ──────────────────────────────────────────────────
    parts.append('  ' + _rect(L_ROLE_CX, ROLE_CY, ROLE_W, ROLE_H, RX,
                               COLOR_USER_BG, COLOR_USER_S,
                               "普通用户", font_size=21, text_fill=COLOR_USER_TEXT))

    # 用户用例向左竖直排列
    for i, label in enumerate(USER_USECASES):
        cy = L_CASE_Y0 + i * CASE_VGAP
        x1, y1 = L_ROLE_CX - ROLE_W // 2, ROLE_CY
        x2, y2 = L_CASE_X + CASE_W // 2, cy
        mid_x = (x1 + x2) // 2
        parts.append(f'  <polyline points="{x1},{y1} {mid_x},{y1} {mid_x},{y2} {x2},{y2}" fill="none" stroke="{COLOR_LINE}" stroke-width="1.2"/>')
        parts.append('  ' + _rect(L_CASE_X, cy, CASE_W, CASE_H, RX,
                                   COLOR_USER_CASE_BG, COLOR_USER_CASE_S,
                                   label, text_fill=COLOR_USER_CASE_TEXT))

    # ── 系统管理员 ────────────────────────────────────────────────
    parts.append('  ' + _rect(R_ROLE_CX, ROLE_CY, ROLE_W, ROLE_H, RX,
                               COLOR_ADMIN_BG, COLOR_ADMIN_S,
                               "系统管理员", font_size=21, text_fill=COLOR_ADMIN_TEXT))

    # 管理员用例向右竖直排列
    for i, label in enumerate(ADMIN_USECASES):
        cy = R_CASE_Y0 + i * CASE_VGAP
        x1, y1 = R_ROLE_CX + ROLE_W // 2, ROLE_CY
        x2, y2 = R_CASE_X - CASE_W // 2, cy
        mid_x = (x1 + x2) // 2
        parts.append(f'  <polyline points="{x1},{y1} {mid_x},{y1} {mid_x},{y2} {x2},{y2}" fill="none" stroke="{COLOR_LINE}" stroke-width="1.2"/>')
        parts.append('  ' + _rect(R_CASE_X, cy, CASE_W, CASE_H, RX,
                                   COLOR_ADMIN_CASE_BG, COLOR_ADMIN_CASE_S,
                                   label, text_fill=COLOR_ADMIN_CASE_TEXT))

    parts.append('  </g>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n", svg_h


if __name__ == "__main__":
    svg, svg_h = build_svg()
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"Generated: {OUTPUT}")
    print(f"  Canvas: {W}x{svg_h}")
