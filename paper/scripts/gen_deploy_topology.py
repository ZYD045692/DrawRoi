"""Generate deploy topology SVG (图6.1 生产环境部署拓扑图).

Layout:
  Internet -> Nginx -> { 用户端, 管理端, 业务层 }
                          业务层 -> MySQL
                          业务层 -> 模型服务层 (GPU server)

Color scheme (per spec):
  用户/前端  = blue   #3b82f6
  管理员     = gray   #6b7280
  业务/后端  = purple #7c3aed
  数据/存储  = green  #22c55e
  模型/推理  = orange #f97316
"""

import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "diagrams")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "deploy_topology.svg")

# ── Style constants ──────────────────────────────────────────────────────────
FONT = '"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Microsoft YaHei", sans-serif'
BG = "#ffffff"
SW = 1.5          # stroke-width
RX = 8            # border radius
TEXT_PRI = "#111827"
TEXT_SEC = "#6b7280"
LABEL_SIZE = 14
SUBLABEL_SIZE = 12

# Color palette
BLUE = "#3b82f6"      # 用户/前端
GRAY = "#6b7280"      # 管理员
PURPLE = "#7c3aed"    # 业务/后端
GREEN = "#22c55e"     # 数据/存储
ORANGE = "#f97316"    # 模型/推理
AMBER = "#f59e0b"     # Nginx / 网关
NEUTRAL = "#9ca3af"   # Internet / 通用

# Arrow marker colours (keyed by semantic role)
ARROW = {
    "blue": BLUE,
    "gray": GRAY,
    "purple": PURPLE,
    "green": GREEN,
    "orange": ORANGE,
    "neutral": NEUTRAL,
}
ARROW_SW = 2.0

# ── Canvas dimensions ────────────────────────────────────────────────────────
W, H = 960, 513


def _svg_start():
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        f'    text {{ font-family: {FONT}; }}',
        "  </style>",
        "  <defs>",
    ]
    for key, color in ARROW.items():
        mid = f"arrow-{key}"
        lines += [
            f'    <marker id="{mid}" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">',
            f'      <polygon points="0 0,10 3.5,0 7" fill="{color}"/>',
            "    </marker>",
        ]
    lines += ["  </defs>"]
    lines.append(f'  <rect width="{W}" height="{H}" fill="{BG}"/>')
    return lines


def _svg_end():
    return ["</svg>"]


# ── Primitive helpers ────────────────────────────────────────────────────────

def _node(x, y, w, h, label, sublabel="", stroke=GRAY, fill=BG):
    """Rounded rectangle node with optional sub-label."""
    lines = [
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{RX}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{SW}"/>',
    ]
    cx, cy = x + w / 2, y + h / 2
    if sublabel:
        lines.append(
            f'  <text x="{cx}" y="{cy - 2}" text-anchor="middle" '
            f'font-size="{LABEL_SIZE}px" font-weight="600" fill="{TEXT_PRI}">{label}</text>'
        )
        lines.append(
            f'  <text x="{cx}" y="{cy + 16}" text-anchor="middle" '
            f'font-size="{SUBLABEL_SIZE}px" font-weight="500" fill="{TEXT_SEC}">{sublabel}</text>'
        )
    else:
        lines.append(
            f'  <text x="{cx}" y="{cy + 5}" text-anchor="middle" '
            f'font-size="{LABEL_SIZE}px" font-weight="600" fill="{TEXT_PRI}">{label}</text>'
        )
    return lines


def _cylinder(x, y, w, h, label, stroke=GREEN, fill=BG):
    """Database cylinder — system_architecture style with stacked ellipses."""
    offset = 28
    rx = w / 2 - offset
    ry = 10
    cx = w / 2
    body_top = ry
    body_h = h - ry
    lines = [f'  <g transform="translate({x}, {y})">']
    # Body rect
    lines.append(f'    <rect x="0" y="{body_top}" width="{w}" height="{body_h}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{SW}"/>')
    # Top arc
    lines.append(f'    <path d="M{offset} {body_top} A{rx} {ry} 0 0 1 {w - offset} {body_top}" '
                 f'fill="none" stroke="{stroke}" stroke-width="{SW}"/>')
    # Decorative internal ellipses
    mid1 = body_top + body_h * 0.35
    mid2 = body_top + body_h * 0.65
    lines.append(f'    <ellipse cx="{cx}" cy="{mid1}" rx="{rx}" ry="{ry}" '
                 f'fill="none" stroke="{stroke}" stroke-width="{SW}" opacity="0.4"/>')
    lines.append(f'    <ellipse cx="{cx}" cy="{mid2}" rx="{rx}" ry="{ry}" '
                 f'fill="none" stroke="{stroke}" stroke-width="{SW}" opacity="0.4"/>')
    # Label
    text_y = body_top + body_h / 2 + 5
    lines.append(f'    <text x="{cx}" y="{text_y}" text-anchor="middle" '
                 f'font-size="{LABEL_SIZE}px" font-weight="600" fill="{TEXT_PRI}">{label}</text>')
    # Bottom ellipse (filled then outline)
    bottom_y = body_top + body_h
    lines.append(f'    <ellipse cx="{cx}" cy="{bottom_y}" rx="{rx}" ry="{ry}" '
                 f'fill="{fill}" stroke="none"/>')
    lines.append(f'    <ellipse cx="{cx}" cy="{bottom_y}" rx="{rx}" ry="{ry}" '
                 f'fill="none" stroke="{stroke}" stroke-width="{SW}"/>')
    lines.append('  </g>')
    return lines


def _cloud(cx, cy, label="Internet"):
    """Cloud shape for Internet."""
    d = (
        f"M {cx - 40} {cy + 10} C {cx - 50} {cy - 20} {cx - 30} {cy - 30} {cx - 10} {cy - 25} "
        f"C {cx - 5} {cy - 45} {cx + 25} {cy - 45} {cx + 35} {cy - 25} "
        f"C {cx + 55} {cy - 25} {cx + 60} {cy + 5} {cx + 40} {cy + 15} "
        f"C {cx + 35} {cy + 35} {cx + 5} {cy + 35} {cx - 5} {cy + 20} "
        f"C {cx - 25} {cy + 30} {cx - 45} {cy + 20} {cx - 40} {cy + 10} Z"
    )
    lines = [
        f'  <path d="{d}" fill="#dbeafe" stroke="{BLUE}" stroke-width="{SW}"/>',
        f'  <text x="{cx}" y="{cy + 5}" text-anchor="middle" '
        f'font-size="{LABEL_SIZE}px" font-weight="600" fill="#1e3a8a">{label}</text>',
    ]
    return lines


def _polyline_arrow(points, color_key="neutral", label="", dash=None):
    """L-shaped polyline arrow (points as list of (x,y) tuples)."""
    color = ARROW[color_key]
    mid = f"arrow-{color_key}"
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    pts_str = " ".join(f"{x},{y}" for x, y in points)
    lines = [
        f'  <polyline points="{pts_str}" fill="none" '
        f'stroke="{color}" stroke-width="{ARROW_SW}"{dash_attr} marker-end="url(#{mid})"/>',
    ]
    if label:
        # Place label at the midpoint of the polyline
        n = len(points)
        if n >= 2:
            idx = n // 2 - 1
            mx = (points[idx][0] + points[idx + 1][0]) / 2
            my = (points[idx][1] + points[idx + 1][1]) / 2
        else:
            mx, my = points[0]
        tw = len(label) * 7.5 + 10
        # Offset label slightly to avoid overlap with line
        lines.append(
            f'  <rect x="{mx - tw / 2}" y="{my - 12}" width="{tw}" height="18" '
            f'fill="{BG}" opacity="0.94" rx="2"/>'
        )
        lines.append(
            f'  <text x="{mx}" y="{my + 2}" text-anchor="middle" '
            f'font-size="12px" font-weight="600" fill="{TEXT_SEC}">{label}</text>'
        )
    return lines


def _container_box(x, y, w, h, label, stroke=GRAY):
    """Dashed container box with label."""
    lines = [
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
        f'fill="#f9fafb" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="6 4"/>',
        f'  <text x="{x + 12}" y="{y + 20}" font-size="13px" font-weight="700" '
        f'fill="{stroke}">{label}</text>',
    ]
    return lines


def _legend(x, y, items):
    """Legend box in bottom-right area."""
    box_w = 195
    box_h = 24 + len(items) * 24
    lines = [
        f'  <rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="6" '
        f'fill="{BG}" stroke="#d1d5db" stroke-width="1"/>',
        f'  <text x="{x + 12}" y="{y + 18}" font-size="13px" font-weight="600" '
        f'fill="{TEXT_PRI}">图例</text>',
    ]
    for i, (ck, lbl) in enumerate(items):
        ly = y + 34 + i * 24
        color = ARROW[ck]
        mid = f"arrow-{ck}"
        lines.append(
            f'  <line x1="{x + 12}" y1="{ly}" x2="{x + 42}" y2="{ly}" '
            f'stroke="{color}" stroke-width="2" marker-end="url(#{mid})"/>'
        )
        lines.append(
            f'  <text x="{x + 44}" y="{ly + 4}" font-size="12px" font-weight="500" '
            f'fill="{TEXT_SEC}">{lbl}</text>'
        )
    return lines


# ── Main diagram ─────────────────────────────────────────────────────────────

def gen_deploy_topology():
    lines = _svg_start()

    # ── Internet cloud ──
    cloud_cx, cloud_cy = 305, 48
    lines += _cloud(cloud_cx, cloud_cy, "Internet")

    # ── Main server container (docker-compose) ──
    ms_x, ms_y, ms_w, ms_h = 40, 100, 540, 410
    lines += _container_box(ms_x, ms_y, ms_w, ms_h, "主服务器（docker-compose）", stroke=GRAY)

    # Nginx
    ngx_x, ngx_y, ngx_w, ngx_h = 160, 128, 260, 50
    lines += _node(ngx_x, ngx_y, ngx_w, ngx_h, "Nginx 反向代理网关",
                   "SSL 终结 / 静态资源 / 路由分发", stroke=AMBER)

    # 用户端
    usr_x, usr_y, usr_w, usr_h = 60, 248, 145, 50
    lines += _node(usr_x, usr_y, usr_w, usr_h, "用户端", "Vue 3 静态资源", stroke=BLUE)

    # 管理端
    adm_x, adm_y, adm_w, adm_h = 225, 248, 145, 50
    lines += _node(adm_x, adm_y, adm_w, adm_h, "管理端", "Vue 3 静态资源", stroke=GRAY)

    # 业务层
    biz_x, biz_y, biz_w, biz_h = 395, 248, 165, 50
    lines += _node(biz_x, biz_y, biz_w, biz_h, "业务层", "Spring Boot :8080", stroke=PURPLE)

    # MySQL
    db_x, db_y, db_w, db_h = 400, 390, 155, 55
    lines += _cylinder(db_x, db_y, db_w, db_h, "MySQL", stroke=GREEN)

    # ── GPU server container ──
    gpu_x, gpu_y, gpu_w, gpu_h = 630, 160, 300, 260
    lines += _container_box(gpu_x, gpu_y, gpu_w, gpu_h, "GPU 服务器（趋动云）", stroke=ORANGE)

    # 模型服务层
    mdl_x, mdl_y, mdl_w, mdl_h = 670, 248, 220, 50
    lines += _node(mdl_x, mdl_y, mdl_w, mdl_h, "模型服务层",
                   "Flask + PyTorch :5000", stroke=ORANGE)

    # ── Connections (L-shaped polylines) ──

    # Internet -> Nginx (straight down)
    lines += _polyline_arrow([(cloud_cx, cloud_cy + 28), (cloud_cx, ngx_y)], color_key="neutral")

    # Nginx -> 用户端 (L-shape: down then left)
    ngx_bot_left = (ngx_x + 40, ngx_y + ngx_h)      # (200, 178)
    usr_top_mid = (usr_x + usr_w / 2, usr_y)          # (132.5, 248)
    lines += _polyline_arrow(
        [ngx_bot_left, (ngx_bot_left[0], 213), (usr_top_mid[0], 213), usr_top_mid],
        color_key="blue", label="静态资源",
    )

    # Nginx -> 管理端 (nearly straight down)
    ngx_bot_mid = (adm_x + adm_w / 2, ngx_y + ngx_h)  # (297.5, 178)
    adm_top_mid = (adm_x + adm_w / 2, adm_y)           # (297.5, 248)
    lines += _polyline_arrow(
        [ngx_bot_mid, adm_top_mid],
        color_key="gray", label="静态资源",
    )

    # Nginx -> 业务层 (L-shape: down then right)
    ngx_bot_right = (ngx_x + ngx_w - 40, ngx_y + ngx_h)  # (380, 178)
    biz_top_mid = (biz_x + biz_w / 2, biz_y)               # (477.5, 248)
    lines += _polyline_arrow(
        [ngx_bot_right, (ngx_bot_right[0], 213), (biz_top_mid[0], 213), biz_top_mid],
        color_key="purple", label="REST API",
    )

    # 业务层 -> MySQL (straight down)
    biz_bot_mid = (biz_x + biz_w / 2, biz_y + biz_h)  # (477.5, 298)
    db_top_mid = (db_x + db_w / 2, db_y)               # (477.5, 390)
    lines += _polyline_arrow(
        [biz_bot_mid, db_top_mid],
        color_key="green", label="JPA",
    )

    # 业务层 -> 模型服务层 (straight line, same Y center)
    biz_right_mid = (biz_x + biz_w, biz_y + biz_h / 2)  # (560, 273)
    mdl_left_mid = (mdl_x, mdl_y + mdl_h / 2)            # (670, 273)
    lines += _polyline_arrow(
        [biz_right_mid, mdl_left_mid],
        color_key="orange", label="HTTP",
    )

    # ── Legend (bottom-right) ──
    legend_x = 700
    legend_y = 340
    lines += _legend(legend_x, legend_y, [
        ("blue", "前端静态资源"),
        ("gray", "管理端静态资源"),
        ("purple", "REST API 请求"),
        ("green", "JPA 数据访问"),
        ("orange", "HTTP 模型调用"),
    ])

    lines += _svg_end()

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    svg_content = "\n".join(lines) + "\n"
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"Generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    gen_deploy_topology()
