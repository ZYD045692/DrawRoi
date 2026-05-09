#!/usr/bin/env python3
"""Generate backend_components.svg (图5.2 业务层组件关系图)."""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "diagrams")
OUT_FILE = os.path.join(OUT_DIR, "backend_components.svg")

# ── Fonts / colors ──
FONT = '"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Microsoft YaHei", sans-serif'
BG = "#ffffff"
TXT = "#111827"
TXT2 = "#6b7280"

# Color scheme
BLUE = "#2563eb"       # 用户/前端
PURPLE = "#7c3aed"     # 业务/后端
GREEN = "#16a34a"      # 数据/存储
ORANGE = "#ea580c"     # 模型/推理
GREY = "#6b7280"       # 管理员

BLUE_LIGHT = "#eff6ff"
PURPLE_LIGHT = "#f5f3ff"
GREEN_LIGHT = "#f0fdf4"
ORANGE_LIGHT = "#fff7ed"
GREY_LIGHT = "#f9fafb"

BLUE_BORDER = "#93c5fd"
PURPLE_BORDER = "#c4b5fd"
GREEN_BORDER = "#86efac"
ORANGE_BORDER = "#fdba74"
GREY_BORDER = "#d1d5db"


def marker(mid, color):
    return (
        f'    <marker id="{mid}" viewBox="0 0 10 7" markerWidth="10" markerHeight="7" '
        f'refX="9" refY="3.5" orient="auto">\n'
        f'      <polygon points="0 0, 10 3.5, 0 7" fill="{color}"/>\n'
        f'    </marker>'
    )


def rect(x, y, w, h, fill, stroke, extra=""):
    return f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{extra}/>'


def text(x, y, content, size=13, weight="600", color=TXT, anchor="middle"):
    return f'  <text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{color}">{content}</text>'


def line(x1, y1, x2, y2, color, marker_id, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.5" marker-end="url(#{marker_id})"{d}/>'


def polyline(points, color, marker_id, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'  <polyline points="{points}" fill="none" stroke="{color}" stroke-width="1.5" marker-end="url(#{marker_id})"{d}/>'


def gen():
    # ── Layout constants ──
    RW = 710       # region width
    RX = 35        # region left x
    RR = RX + RW   # region right edge = 745

    # Y positions
    client_y = 20
    client_h = 34

    jwt_y = 72
    jwt_h = 82

    ctrl_y = 174
    ctrl_h = 110

    svc_y = 306
    svc_h = 100

    repo_y = 430
    repo_h = 70

    db_cy = 535

    # Right-side nodes
    RX2 = 790  # right nodes left x

    # ── SVG start ──
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 780">',
        '  <style>',
        f'    text {{ font-family: {FONT}; }}',
        '  </style>',
        '  <defs>',
        marker("a-rest", "#c02660"),
        marker("a-ws", "#4b5563"),
        marker("a-data", "#15803d"),
        marker("a-http", "#c2410c"),
        marker("a-default", "#5a5a5a"),
        '  </defs>',
        f'  <rect width="1040" height="780" fill="{BG}"/>',
    ]

    # ── 客户端请求 ──
    cw = 250
    cx = RX + (RW - cw) // 2
    lines.append(f'  <rect x="{cx}" y="{client_y}" width="{cw}" height="{client_h}" rx="8" fill="{BLUE_LIGHT}" stroke="{BLUE_BORDER}" stroke-width="1.5"/>')
    lines.append(text(cx + cw // 2, client_y + 22, "客户端请求", 13, "600", TXT))

    # ── JWT认证过滤器 ──
    lines.append(rect(RX, jwt_y, RW, jwt_h, GREY_LIGHT, GREY_BORDER))
    jwt_cx = RX + RW // 2
    lines.append(text(jwt_cx, jwt_y + 20, "JWT 认证过滤器 (JwtAuthenticationFilter)", 13, "600", TXT))
    lines.append(text(jwt_cx, jwt_y + 38, "校验Token签名与有效期 · 路径分级处理", 11, "400", TXT2))
    lines.append(text(jwt_cx, jwt_y + 54, "公开路径放行(/auth/, /pictures/, /drawRoi)", 10.5, "400", TXT2))
    lines.append(text(jwt_cx, jwt_y + 70, "/admin/ 额外校验管理员角色", 10.5, "400", TXT2))

    # ── Controller层 ──
    lines.append(f'  <rect x="{RX}" y="{ctrl_y}" width="{RW}" height="{ctrl_h}" rx="8" fill="{BLUE_LIGHT}" stroke="{BLUE_BORDER}" stroke-width="1" stroke-dasharray="6,3"/>')
    lines.append(text(RX + 12, ctrl_y + 16, "Controller 层", 12, "600", TXT2, "start"))

    controllers = [
        ("AuthController",     4000, BLUE,   BLUE_LIGHT,   BLUE_BORDER),
        ("AdminController",    4001, GREY,   GREY_LIGHT,   GREY_BORDER),
        ("TaskController",     4002, BLUE,   BLUE_LIGHT,   BLUE_BORDER),
        ("InferenceController",4003, BLUE,   BLUE_LIGHT,   BLUE_BORDER),
        ("ModelController",    4004, BLUE,   BLUE_LIGHT,   BLUE_BORDER),
        ("ApiKeyController",   4005, BLUE,   BLUE_LIGHT,   BLUE_BORDER),
        ("OpenAPIController",  4006, BLUE,   BLUE_LIGHT,   BLUE_BORDER),
    ]
    n_ctrl = len(controllers)
    ctrl_gap = 8
    ctrl_node_w = 90
    total_ctrl_w = n_ctrl * ctrl_node_w + (n_ctrl - 1) * ctrl_gap
    ctrl_sx = RX + (RW - total_ctrl_w) // 2
    ctrl_node_h = 36
    ctrl_node_y = ctrl_y + 30

    for i, (name, port, _tc, fc, sc) in enumerate(controllers):
        nx = ctrl_sx + i * (ctrl_node_w + ctrl_gap)
        ncx = nx + ctrl_node_w // 2
        lines.append(rect(nx, ctrl_node_y, ctrl_node_w, ctrl_node_h, fc, sc))
        lines.append(text(ncx, ctrl_node_y + 18, name, 10, "400", TXT))
        lines.append(text(ncx, ctrl_node_y + ctrl_node_h + 14, str(port), 9, "400", "#999999"))

    # ── Service层 ──
    lines.append(f'  <rect x="{RX}" y="{svc_y}" width="{RW}" height="{svc_h}" rx="8" fill="{PURPLE_LIGHT}" stroke="{PURPLE_BORDER}" stroke-width="1" stroke-dasharray="6,3"/>')
    lines.append(text(RX + 12, svc_y + 16, "Service 层", 12, "600", TXT2, "start"))

    services = [
        ("TaskService",      PURPLE, PURPLE_LIGHT, PURPLE_BORDER),
        ("InferenceService",  PURPLE, PURPLE_LIGHT, PURPLE_BORDER),
        ("FileService",       PURPLE, PURPLE_LIGHT, PURPLE_BORDER),
        ("TaskSimulator",     ORANGE, ORANGE_LIGHT, ORANGE_BORDER),
    ]
    n_svc = len(services)
    svc_gap = 8
    svc_node_w = 160
    svc_node_h = 36
    total_svc_w = n_svc * svc_node_w + (n_svc - 1) * svc_gap
    svc_sx = RX + (RW - total_svc_w) // 2
    svc_node_y = svc_y + 30

    for i, (name, _tc, fc, sc) in enumerate(services):
        nx = svc_sx + i * (svc_node_w + svc_gap)
        ncx = nx + svc_node_w // 2
        lines.append(rect(nx, svc_node_y, svc_node_w, svc_node_h, fc, sc))
        lines.append(text(ncx, svc_node_y + 18, name, 11, "400", TXT))

    svc_bottom = svc_node_y + svc_node_h  # 372

    # ── Repository层 ──
    lines.append(f'  <rect x="{RX}" y="{repo_y}" width="{RW}" height="{repo_h}" rx="8" fill="{GREEN_LIGHT}" stroke="{GREEN_BORDER}" stroke-width="1" stroke-dasharray="6,3"/>')
    lines.append(text(RX + 12, repo_y + 16, "Repository 层", 12, "600", TXT2, "start"))

    repos = [
        "UserRepository",
        "TaskRepository",
        "TaskDetailRepository",
        "ApiKeyRepository",
    ]
    n_repo = len(repos)
    repo_gap = 8
    repo_node_w = 155
    repo_node_h = 28
    total_repo_w = n_repo * repo_node_w + (n_repo - 1) * repo_gap
    repo_sx = RX + (RW - total_repo_w) // 2
    repo_node_y = repo_y + 28

    for i, name in enumerate(repos):
        nx = repo_sx + i * (repo_node_w + repo_gap)
        ncx = nx + repo_node_w // 2
        lines.append(rect(nx, repo_node_y, repo_node_w, repo_node_h, GREEN_LIGHT, GREEN_BORDER))
        lines.append(text(ncx, repo_node_y + 15, name, 9.5, "400", TXT))

    repo_bottom = repo_node_y + repo_node_h  # 486

    # ── MySQL cylinder ──
    db_rx = 110
    db_ry = 10
    db_h = 55
    db_cx = RX + RW // 2
    lines.append(f'  <ellipse cx="{db_cx}" cy="{db_cy}" rx="{db_rx}" ry="{db_ry}" fill="{GREEN_LIGHT}" stroke="{GREEN_BORDER}" stroke-width="1.5"/>')
    lines.append(f'  <line x1="{db_cx - db_rx}" y1="{db_cy}" x2="{db_cx - db_rx}" y2="{db_cy + db_h}" stroke="{GREEN_BORDER}" stroke-width="1.5"/>')
    lines.append(f'  <line x1="{db_cx + db_rx}" y1="{db_cy}" x2="{db_cx + db_rx}" y2="{db_cy + db_h}" stroke="{GREEN_BORDER}" stroke-width="1.5"/>')
    lines.append(f'  <rect x="{db_cx - db_rx}" y="{db_cy}" width="{db_rx * 2}" height="{db_h}" fill="{GREEN_LIGHT}" stroke="none"/>')
    lines.append(f'  <ellipse cx="{db_cx}" cy="{db_cy + db_h}" rx="{db_rx}" ry="{db_ry}" fill="{GREEN_LIGHT}" stroke="{GREEN_BORDER}" stroke-width="1.5"/>')
    lines.append(text(db_cx, db_cy + 25, "MySQL 数据库", 12, "600", TXT))
    lines.append(text(db_cx, db_cy + 42, "JDBC / JPA", 10, "400", TXT2))

    # ── Right-side nodes ──
    rw = 150
    rx2 = RX2

    # TaskProgressPublisher
    tp_y = 290
    tp_h = 72
    lines.append(rect(rx2, tp_y, rw, tp_h, PURPLE_LIGHT, PURPLE_BORDER))
    lines.append(text(rx2 + rw // 2, tp_y + 17, "TaskProgressPublisher", 10, "400", TXT))
    lines.append(text(rx2 + rw // 2, tp_y + 32, "(WebSocket)", 10, "400", TXT))
    lines.append(text(rx2 + rw // 2, tp_y + 49, "维护任务标识与", 9, "400", TXT2))
    lines.append(text(rx2 + rw // 2, tp_y + 62, "WebSocket会话映射", 9, "400", TXT2))

    # 模型推理服务
    mi_y = 400
    mi_h = 58
    lines.append(rect(rx2, mi_y, rw, mi_h, ORANGE_LIGHT, ORANGE_BORDER))
    lines.append(text(rx2 + rw // 2, mi_y + 22, "模型推理服务 :5000", 10, "400", TXT))
    lines.append(text(rx2 + rw // 2, mi_y + 40, "Flask + PyTorch", 10, "400", TXT))

    # 全局异常处理器
    eh_y = 495
    eh_h = 58
    lines.append(rect(rx2, eh_y, rw, eh_h, GREY_LIGHT, GREY_BORDER))
    lines.append(text(rx2 + rw // 2, eh_y + 17, "全局异常处理器", 10, "400", TXT))
    lines.append(text(rx2 + rw // 2, eh_y + 32, "GlobalExceptionHandler", 10, "400", TXT))
    lines.append(text(rx2 + rw // 2, eh_y + 48, "统一错误响应格式", 9, "400", TXT2))

    # ── Connections ──
    ccx = RX + RW // 2  # center x of main region = 390

    # 1) 客户端 → JWT (vertical, gray)
    lines.append(line(ccx, client_y + client_h, ccx, jwt_y, "#5a5a5a", "a-default"))

    # 2) JWT → Controller (vertical, gray)
    lines.append(line(ccx, jwt_y + jwt_h, ccx, ctrl_y, "#5a5a5a", "a-default"))

    # 3) Controller → Service (vertical, gray)
    lines.append(line(ccx, ctrl_y + ctrl_h, ccx, svc_y, "#5a5a5a", "a-default"))

    # 4) Service → Repository (vertical, gray/data)
    lines.append(line(ccx, svc_bottom, ccx, repo_y, "#5a5a5a", "a-default"))

    # 5) Repository → MySQL (vertical, gray/data)
    lines.append(line(ccx, repo_bottom, ccx, db_cy - db_ry, "#5a5a5a", "a-data"))

    # 6) TaskSimulator → TaskProgressPublisher (horizontal at svc mid-height, dashed, ws)
    # Route: right from TaskSimulator center → out Service right edge → right to right-node
    ts_cx = svc_sx + 3 * (svc_node_w + svc_gap) + svc_node_w // 2  # TaskSimulator center
    ts_mid = svc_node_y + svc_node_h // 2  # mid-height of TaskSimulator
    lines.append(polyline(
        f"{ts_cx},{ts_mid} {RR},{ts_mid} {RR},{tp_y + tp_h // 2} {rx2},{tp_y + tp_h // 2}",
        "#5a5a5a", "a-ws", "5,3"
    ))

    # 7) InferenceService → 模型推理服务 (L-shape, http)
    # Route: exit Service bottom → down to gap (above Repository) → right past region edge → right to right-node
    is_cx = svc_sx + 1 * (svc_node_w + svc_gap) + svc_node_w // 2  # InferenceService center
    mi_mid = mi_y + mi_h // 2
    WP_X = 770  # waypoint x between region edge (745) and right nodes (790)
    GAP_Y = repo_y - 12  # y in gap between Service and Repository regions (= 418)
    lines.append(polyline(
        f"{is_cx},{svc_bottom} {is_cx},{GAP_Y} {WP_X},{GAP_Y} {WP_X},{mi_mid} {rx2},{mi_mid}",
        "#5a5a5a", "a-http"
    ))

    # 8) Service → 全局异常处理器 (Z-shape, default)
    # Route: exit Service bottom → down to gap → right to WP_X → down to eh_mid → right to right-node
    scx_generic = svc_sx + svc_node_w // 2  # TaskService center as generic exit
    eh_mid = eh_y + eh_h // 2
    lines.append(polyline(
        f"{scx_generic},{svc_bottom} {scx_generic},{GAP_Y} {WP_X},{GAP_Y} {WP_X},{eh_mid} {rx2},{eh_mid}",
        "#5a5a5a", "a-default"
    ))

    # ── Legend (bottom-right) ──
    lx = 790
    ly = 640
    lw = 220
    lh = 110
    lines.append(f'  <rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="6" fill="{BG}" stroke="#d1d5db" stroke-width="1"/>')
    lines.append(text(lx + 12, ly + 18, "图例", 12, "600", TXT, "start"))

    legend_items = [
        ("REST 请求",       "#c02660", "a-rest",   False),
        ("WebSocket 事件",   "#4b5563", "a-ws",     True),
        ("数据访问",         "#15803d", "a-data",   False),
        ("HTTP 调用",        "#c2410c", "a-http",   False),
        ("默认流程",         "#5a5a5a", "a-default", False),
    ]
    for i, (lbl, color, mid, dash) in enumerate(legend_items):
        iy = ly + 32 + i * 15
        dash_attr = ' stroke-dasharray="5,3"' if dash else ""
        lines.append(f'  <line x1="{lx + 12}" y1="{iy}" x2="{lx + 42}" y2="{iy}" stroke="{color}" stroke-width="1.5" marker-end="url(#{mid})"{dash_attr}/>')
        lines.append(text(lx + 48, iy + 4, lbl, 9.5, "400", TXT, "start"))

    lines.append('</svg>')

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated: {OUT_FILE}")


if __name__ == "__main__":
    gen()
