#!/usr/bin/env python3
"""Generate backend_components.svg — 图5.2 业务层组件关系图 (Optimized Layout v2).

Layout:
  Main vertical flow (centered, top to bottom):
    客户端请求 → JWT认证过滤器 → Controller层 → Service层 → Repository层 → MySQL

  Right panel (cross-cutting / external components):
    模型推理服务 / WebSocket推送器 / 全局异常处理器 / 当前用户参数解析器

Arrow conventions:
  REST 请求      — 红色实线
  WebSocket 推送 — 灰色虚线
  数据库访问     — 绿色实线
  HTTP 调用      — 橙色实线
  主流程调用链   — 深灰实线
  横切关注点     — 浅灰虚线
"""

import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(SCRIPT_DIR, "backend_components.svg")

# ── Style constants ──────────────────────────────────────────────────────────
FONT = ('"Helvetica Neue", Helvetica, Arial, '
        '"PingFang SC", "Microsoft YaHei", sans-serif')
BG = "#ffffff"
SW = 1.5
RX = 8
TEXT_PRI = "#1f2937"
TEXT_SEC = "#6b7280"

# Arrow palette
RED = "#ef4444"
GRAY = "#6b7280"
GREEN = "#22c55e"
ORANGE = "#f59e0b"
DARK_GRAY = "#374151"
LGRAY = "#9ca3af"

# Node stroke palette
BLUE = "#3b82f6"
PURPLE = "#7c3aed"
INDIGO = "#6366f1"

# Fill tints
FILL_PURPLE = "#f5f3ff"
FILL_BLUE = "#eff6ff"
FILL_GREEN = "#f0fdf4"
FILL_AMBER = "#fff7ed"
FILL_GRAY = "#f9fafb"
FILL_INDIGO = "#eef2ff"

# Background zone tints (subtle)
ZONE_TINT_LEFT = "#fafbfc"

# Shadow
SHADOW_COLOR = "rgba(0,0,0,0.06)"
SHADOW_DROP = "rgba(0,0,0,0.04)"

# Arrow definitions: key → (color, dash, label_cn)
ARROW_DEFS = {
    "rest":  (RED,       "",       "REST 请求"),
    "ws":    ("#3b82f6", "",       "WebSocket 推送"),
    "db":    (GREEN,     "",       "数据库访问"),
    "http":  (ORANGE,    "",       "HTTP 调用"),
    "main":  (DARK_GRAY, "",       "主流程调用链"),
    "cross": (LGRAY,     "6 4",    "横切关注点"),
}

W, H = 980, 811


def _cw(text: str) -> float:
    """Approximate character width: CJK=1.0, ASCII=0.6."""
    return sum(1.0 if ord(c) > 127 else 0.6 for c in text)


# ═══════════════════════════════════════════════════════════════════════════════
# Layout coordinates (Compact)
#   Main column:   x ∈ [10, 550],   usable x ∈ [30, 530],   center = 280
#   Right panel:   x ∈ [620, 970],  usable x ∈ [620, 970],  center = 795
#   Margins: top/bottom=3px, left/right=10px
# ═══════════════════════════════════════════════════════════════════════════════

MC_X = 10                    # main column left  (left margin 10px)
MC_W = 540                   # main column width
MC_CX = MC_X + MC_W // 2     # 280
MC_R = MC_X + MC_W           # 550
MC_LU = MC_X + 20            # 30   (left usable)
MC_UW = MC_W - 40            # 500  (usable width)

RP_X = 620                   # right panel left  (MC_R + 70 gap)
RP_W = 350                   # right panel width
RP_CX = RP_X + RP_W // 2     # 795
RP_L = RP_X                  # right panel left edge (for connections)

# Background zone
ZONE_X1, ZONE_X2 = MC_X - 10, MC_R + 10

# Y positions — main flow (top margin 3px, bottom margin 3px)
Y_CL   = 3                   # 客户端请求
Y_JW   = 91                  # JWT 过滤器
Y_CT   = 191                 # Controller 容器
Y_SV   = 405                 # Service 容器
Y_RP   = 563                 # Repository 容器
Y_DB   = 735                 # MySQL 圆柱体

H_CL   = 50
H_JW   = 60
H_CT   = 170
H_SV   = 110
H_RP   = 130
H_DB   = 64

# Controller internal rows
CT_R1Y = Y_CT + 34           # 225
CT_R2Y = Y_CT + 96           # 287
CT_RH  = 50

# Service internal row
SV_RY = Y_SV + 34            # 439
SV_RH = 56

# Repository internal rows
RP_R1Y = Y_RP + 34           # 597
RP_R2Y = Y_RP + 82           # 645
RP_RH  = 42

# Right panel Y positions (tighter spacing)
R_Y1 = 91                    # 模型推理服务
R_Y2 = 217                   # WebSocket 推送器
R_Y3 = 343                   # 全局异常处理器
R_Y4 = 469                   # 当前用户参数解析器
R_RH = 64


# ═══════════════════════════════════════════════════════════════════════════════
# SVG generation
# ═══════════════════════════════════════════════════════════════════════════════

def generate():
    lines = []
    L = lines.append

    # ── SVG header ────────────────────────────────────────────────────────
    L(f'<svg xmlns="http://www.w3.org/2000/svg" '
      f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    L(f'  <style>text {{ font-family: {FONT}; }}</style>')

    # ── Defs: filters + arrow markers ─────────────────────────────────────
    L('  <defs>')

    # Drop shadow filter for cards
    L('    <filter id="cardShadow" x="-4%" y="-4%" width="112%" height="120%">')
    L('      <feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#000000" flood-opacity="0.07"/>')
    L('    </filter>')

    # Subtle shadow for small nodes
    L('    <filter id="softShadow" x="-5%" y="-8%" width="112%" height="130%">')
    L('      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#000000" flood-opacity="0.06"/>')
    L('    </filter>')

    for key, (color, dash, _) in ARROW_DEFS.items():
        L(f'    <marker id="arrow-{key}" markerWidth="10" markerHeight="7" '
          f'refX="9" refY="3.5" orient="auto">')
        L(f'      <polygon points="0 0,10 3.5,0 7" fill="{color}"/>')
        L('    </marker>')

    # Label bg pattern
    L('  </defs>')

    # Background
    L(f'  <rect width="{W}" height="{H}" fill="{BG}"/>')

    # Subtle left-zone background tint
    L(f'  <rect x="{ZONE_X1}" y="10" width="{ZONE_X2 - ZONE_X1}" height="{H - 20}" '
      f'rx="14" fill="{ZONE_TINT_LEFT}" stroke="none"/>')


    # ── Helper functions ──────────────────────────────────────────────────

    def node(x, y, w, h, label, *, stroke=DARK_GRAY, fill=BG,
             fs=13, bold=True, sub="", subs=11, tc=TEXT_PRI, sc=TEXT_SEC,
             shadow="cardShadow"):
        """Rounded-rect node with optional subtitle and drop shadow."""
        fw = ' font-weight="600"' if bold else ''
        tx, ty = x + w / 2, y + h / 2
        filter_attr = f' filter="url(#{shadow})"' if shadow else ''
        L(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{RX}" '
          f'fill="{fill}" stroke="{stroke}" stroke-width="{SW}"{filter_attr}/>')
        if sub:
            L(f'  <text x="{tx}" y="{ty - 2}" text-anchor="middle" '
              f'font-size="{fs}px"{fw} fill="{tc}">{label}</text>')
            L(f'  <text x="{tx}" y="{ty + 18}" text-anchor="middle" '
              f'font-size="{subs}px" font-weight="500" fill="{sc}">{sub}</text>')
        else:
            L(f'  <text x="{tx}" y="{ty + 5}" text-anchor="middle" '
              f'font-size="{fs}px"{fw} fill="{tc}">{label}</text>')

    def container(x, y, w, h, label, *, stroke=LGRAY, fill=FILL_GRAY):
        """Dashed container box with layer label."""
        L(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" '
          f'fill="{fill}" stroke="{stroke}" stroke-width="1" '
          f'stroke-dasharray="6 3" opacity="0.85"/>')
        L(f'  <text x="{x + 16}" y="{y + 22}" font-size="13px" '
          f'font-weight="700" fill="{stroke}">{label}</text>')

    def cylinder(x, y, w, h, label, *, stroke=GREEN, fill=BG):
        """Database cylinder."""
        off, rx_e, ry_e = 28, w / 2 - 28, 9
        cx, bt, bh = w / 2, ry_e, h - ry_e
        filter_attr = f' filter="url(#cardShadow)"'
        L(f'  <g transform="translate({x}, {y})">')
        L(f'    <rect x="0" y="{bt}" width="{w}" height="{bh}" '
          f'fill="{fill}" stroke="{stroke}" stroke-width="{SW}"{filter_attr}/>')
        L(f'    <path d="M{off} {bt} A{rx_e} {ry_e} 0 0 1 {w - off} {bt}" '
          f'fill="none" stroke="{stroke}" stroke-width="{SW}"/>')
        m1, m2 = bt + bh * 0.35, bt + bh * 0.65
        L(f'    <ellipse cx="{cx}" cy="{m1}" rx="{rx_e}" ry="{ry_e}" '
          f'fill="none" stroke="{stroke}" stroke-width="{SW}" opacity="0.35"/>')
        L(f'    <ellipse cx="{cx}" cy="{m2}" rx="{rx_e}" ry="{ry_e}" '
          f'fill="none" stroke="{stroke}" stroke-width="{SW}" opacity="0.35"/>')
        L(f'    <text x="{cx}" y="{bt + bh / 2 + 5}" text-anchor="middle" '
          f'font-size="14px" font-weight="600" fill="{TEXT_PRI}">{label}</text>')
        by = bt + bh
        L(f'    <ellipse cx="{cx}" cy="{by}" rx="{rx_e}" ry="{ry_e}" '
          f'fill="{fill}" stroke="none"/>')
        L(f'    <ellipse cx="{cx}" cy="{by}" rx="{rx_e}" ry="{ry_e}" '
          f'fill="none" stroke="{stroke}" stroke-width="{SW}"/>')
        L('  </g>')

    def polyline(pts, key="main", *, label="", label_at=None, label_bg=None):
        """Polyline arrow with optional label.
        label_at: (x, y) override for label position, else auto-computed.
        """
        color, dash, _ = ARROW_DEFS[key]
        dash_a = f' stroke-dasharray="{dash}"' if dash else ""
        pts_s = " ".join(f"{int(x)},{int(y)}" for x, y in pts)
        L(f'  <polyline points="{pts_s}" fill="none" '
          f'stroke="{color}" stroke-width="1.8"{dash_a} stroke-linejoin="round" '
          f'marker-end="url(#arrow-{key})"/>')
        if label:
            if label_at:
                mx, my = label_at
            elif len(pts) == 5:
                mx = (pts[1][0] + pts[2][0]) / 2
                my = pts[1][1] - 16
            elif len(pts) == 4:
                mx = (pts[0][0] + pts[1][0]) / 2 + 20
                my = pts[0][1] - 16
            else:
                mx = (pts[0][0] + pts[-1][0]) / 2
                my = (pts[0][1] + pts[-1][1]) / 2 - 16
            tw = _cw(label) * 11.5 + 18
            lbg = label_bg if label_bg else BG
            # Better label: rounded rect with slight border
            L(f'  <rect x="{int(mx - tw / 2)}" y="{int(my - 11)}" '
              f'width="{int(tw)}" height="22" rx="5" fill="{lbg}" '
              f'stroke="{color}" stroke-width="0.8" opacity="0.95"/>')
            L(f'  <text x="{int(mx)}" y="{int(my + 4)}" text-anchor="middle" '
              f'font-size="11px" font-weight="600" fill="{color}">{label}</text>')

    def sarrow(x1, y1, x2, y2, key="main", *, label=""):
        """Straight arrow."""
        polyline([(x1, y1), (x2, y2)], key, label=label)

    # ══════════════════════════════════════════════════════════════════════
    # NODES — Main vertical chain
    # ══════════════════════════════════════════════════════════════════════

    # 客户端请求 (wider, centered)
    node(MC_CX - 120, Y_CL, 240, H_CL, "客户端请求",
         stroke=DARK_GRAY, fill=BG,
         sub="HTTP REST API", shadow="cardShadow")

    # JWT 认证过滤器
    node(MC_X + 10, Y_JW, MC_W - 20, H_JW, "JWT 认证过滤器",
         stroke=INDIGO, fill=FILL_INDIGO,
         sub="签名校验 · 角色鉴权 · 路径分级放行", shadow="cardShadow")

    # ── Controller 层容器 ────────────────────────────────────────────────
    container(MC_X, Y_CT, MC_W, H_CT, "Controller 层", stroke=BLUE, fill=FILL_BLUE)

    # Row 1: 3 controllers (evenly distributed in usable width)
    ctrl_r1_names = ["AuthController", "AdminController", "TaskController"]
    ctrl_r1_w = [120, 126, 122]           # total = 368
    gap_r1 = (MC_UW - sum(ctrl_r1_w)) // (len(ctrl_r1_w) + 1)   # (500-368)//4 = 33
    cx1 = MC_LU + gap_r1
    for name, cw in zip(ctrl_r1_names, ctrl_r1_w):
        node(cx1, CT_R1Y, cw, CT_RH, name, stroke=BLUE, fill=FILL_BLUE, fs=11.5, bold=False,
             shadow="softShadow")
        cx1 += cw + gap_r1

    # Row 2: 4 controllers (evenly distributed)
    ctrl_r2_names = ["InferenceController", "ModelController",
                     "ApiKeyController", "OpenApiController"]
    ctrl_r2_w = [118, 104, 104, 114]      # total = 440
    gap_r2 = (MC_UW - sum(ctrl_r2_w)) // (len(ctrl_r2_names) + 1)   # (500-440)//5 = 12
    cx2 = MC_LU + gap_r2
    for name, cw in zip(ctrl_r2_names, ctrl_r2_w):
        node(cx2, CT_R2Y, cw, CT_RH, name, stroke=BLUE, fill=FILL_BLUE, fs=11, bold=False,
             shadow="softShadow")
        cx2 += cw + gap_r2

    # ── Service 层容器 ───────────────────────────────────────────────────
    container(MC_X, Y_SV, MC_W, H_SV, "Service 层", stroke=PURPLE, fill=FILL_PURPLE)

    svc_defs = [
        ("TaskService",      "任务调度管理",     PURPLE, BG),
        ("FileService",      "文件存储管理",     PURPLE, BG),
        ("InferenceService", "模型推理调用",     PURPLE, BG),
        ("TaskSimulator",    "异步推理编排",     ORANGE, FILL_AMBER),
    ]
    svc_w = 114
    gap_sv = (MC_UW - len(svc_defs) * svc_w) // (len(svc_defs) + 1)  # (500-456)//5 = 8
    sv_positions = []  # track x positions for arrow routing
    sx = MC_LU + gap_sv
    for name, desc, sc, fc in svc_defs:
        node(sx, SV_RY, svc_w, SV_RH, name, stroke=sc, fill=fc, fs=11.5, bold=True,
             sub=desc, subs=10, shadow="softShadow")
        sv_positions.append((sx, sx + svc_w))
        sx += svc_w + gap_sv

    # ── Repository 层容器 ────────────────────────────────────────────────
    container(MC_X, Y_RP, MC_W, H_RP, "Repository 层", stroke=GREEN, fill=FILL_GREEN)

    # Row 1: 4 repos
    repo_r1 = ["UserRepository", "AdminUserRepository",
               "ApiKeyRepository", "TaskRepository"]
    gap_rp1 = 10
    rp_w1 = (MC_UW - (len(repo_r1) - 1) * gap_rp1) // len(repo_r1)  # (500-30)//4 = 117
    rx1 = MC_LU
    for rn in repo_r1:
        node(rx1, RP_R1Y, rp_w1, RP_RH, rn, stroke=GREEN, fill=FILL_GREEN, fs=9.5, bold=False,
             shadow="softShadow")
        rx1 += rp_w1 + gap_rp1

    # Row 2: 3 repos
    repo_r2 = ["TaskDetailRepository", "TaskDetailMarkRepository", "ModelRepository"]
    gap_rp2 = 12
    rp_w2 = (MC_UW - (len(repo_r2) - 1) * gap_rp2) // len(repo_r2)  # (500-24)//3 = 158
    rx2 = MC_LU
    for rn in repo_r2:
        node(rx2, RP_R2Y, rp_w2, RP_RH, rn, stroke=GREEN, fill=FILL_GREEN, fs=9.5, bold=False,
             shadow="softShadow")
        rx2 += rp_w2 + gap_rp2

    # ── MySQL (centered on main column) ──────────────────────────────────
    db_w = 240
    cylinder(MC_CX - db_w // 2, Y_DB, db_w, H_DB, "MySQL", stroke="#0891b2")

    # ── Right panel nodes ────────────────────────────────────────────────
    rp_defs = [
        (R_Y1, "模型推理服务",       "Flask + PyTorch  :5000",   ORANGE, FILL_AMBER),
        (R_Y2, "WebSocket 推送器",   "TaskProgressPublisher",     GRAY,   FILL_GRAY),
        (R_Y3, "全局异常处理器",     "GlobalExceptionHandler",    LGRAY,  FILL_GRAY),
        (R_Y4, "当前用户参数解析器", "CurrentUserArgumentResolver", LGRAY, FILL_GRAY),
    ]
    for ry, title, desc, sc, fc in rp_defs:
        node(RP_X, ry, RP_W, R_RH, title, stroke=sc, fill=fc, fs=13, bold=True,
             sub=desc, subs=11, shadow="cardShadow")

    # ══════════════════════════════════════════════════════════════════════
    # CONNECTIONS
    # ══════════════════════════════════════════════════════════════════════

    # 1. 客户端请求 → JWT  (REST, red)
    mid_y = (Y_CL + H_CL + Y_JW) / 2
    polyline([(MC_CX, Y_CL + H_CL), (MC_CX, Y_JW)], key="rest", label="REST",
             label_at=(MC_CX, mid_y))

    # 2. JWT → Controller  (main)
    sarrow(MC_CX, Y_JW + H_JW, MC_CX, Y_CT, key="main")

    # 3. Controller → Service  (main)
    sarrow(MC_CX, Y_CT + H_CT, MC_CX, Y_SV, key="main")

    # 4. Service → Repository  (main)
    sarrow(MC_CX, Y_SV + H_SV, MC_CX, Y_RP, key="main")

    # 5. Repository → MySQL  (database, green)
    sarrow(MC_CX, Y_RP + H_RP, MC_CX, Y_DB, key="db")

    # 6. InferenceService → 模型推理服务  (HTTP, orange)
    #    Route: top-center → Controller/Service swimlane center → right → up → right into target
    isvc_cx = sv_positions[2][0] + svc_w / 2   # center x of InferenceService
    isvc_ty = SV_RY                             # top y of InferenceService
    rp1_cy = R_Y1 + R_RH // 2                  # vertical center of target
    mid_y = (Y_CT + H_CT + Y_SV) // 2          # horizontal center line between Controller and Service

    polyline([(isvc_cx, isvc_ty),               # top-center of InferenceService
              (isvc_cx, mid_y),                  # to swimlane horizontal center line
              (RP_L - 20, mid_y),               # go right
              (RP_L - 20, rp1_cy),              # up to target center y
              (RP_L, rp1_cy)],                  # right into target
             key="http", label="HTTP",
             label_at=((isvc_cx + RP_L - 20) / 2, mid_y))

    # 7. TaskSimulator → WebSocket 推送器  (WebSocket, gray dashed)
    #    Route: exit right-edge → right → up to target
    tsim_r = sv_positions[3][1]                 # right edge of TaskSimulator
    tsim_ry = SV_RY + SV_RH - 14               # lower part of row
    rp2_cy = R_Y2 + R_RH // 2                  # vertical center of target

    polyline([(tsim_r, tsim_ry),
              (RP_L - 50, tsim_ry),
              (RP_L - 50, rp2_cy),
              (RP_L, rp2_cy)],
             key="ws", label="WebSocket 推送")

    # 8. Controller container → 全局异常处理器  (cross-cutting, light gray dashed)
    ct_r = MC_R                                # right edge of Controller container
    ct_my = Y_CT + H_CT // 2                   # center y of Controller
    rp3_cy = R_Y3 + R_RH // 2
    mid_x = RP_L - 30                          # intermediate x near right panel
    polyline([(ct_r, ct_my - 14),
              (mid_x, ct_my - 14),
              (mid_x, rp3_cy),
              (RP_L, rp3_cy)],
             key="cross", label="AOP 拦截",
             label_at=(mid_x + 16, (ct_my - 14 + rp3_cy) // 2))

    # 9. Controller container → 当前用户参数解析器  (cross-cutting)
    rp4_cy = R_Y4 + R_RH // 2
    polyline([(ct_r, ct_my + 14),
              (mid_x, ct_my + 14),
              (mid_x, rp4_cy),
              (RP_L, rp4_cy)],
             key="cross", label="参数注入",
             label_at=(mid_x + 16, (ct_my + 14 + rp4_cy) // 2 + 40))

    # ══════════════════════════════════════════════════════════════════════
    # LEGEND  (bottom-right, below right panel)
    # ══════════════════════════════════════════════════════════════════════

    leg_x, leg_y = 650, 550
    n_items = len(ARROW_DEFS)
    leg_w, leg_h = 220, 32 + n_items * 22
    L(f'  <rect x="{leg_x}" y="{leg_y}" width="{leg_w}" height="{leg_h}" '
      f'rx="8" fill="{BG}" stroke="#d1d5db" stroke-width="1" '
      f'filter="url(#cardShadow)"/>')
    L(f'  <text x="{leg_x + 16}" y="{leg_y + 22}" font-size="13px" '
      f'font-weight="700" fill="{TEXT_PRI}">图例</text>')

    for i, (key, (color, dash, label_cn)) in enumerate(ARROW_DEFS.items()):
        iy = leg_y + 40 + i * 22
        dash_a = f' stroke-dasharray="{dash}"' if dash else ""
        L(f'  <line x1="{leg_x + 16}" y1="{iy}" x2="{leg_x + 48}" y2="{iy}" '
          f'stroke="{color}" stroke-width="1.8"{dash_a} '
          f'marker-end="url(#arrow-{key})"/>')
        L(f'  <text x="{leg_x + 58}" y="{iy + 4}" font-size="11.5px" '
          f'font-weight="500" fill="{TEXT_SEC}">{label_cn}</text>')

    L('</svg>')
    return "\n".join(lines) + "\n"


def main():
    svg = generate()
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated: {OUT_FILE}  ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
