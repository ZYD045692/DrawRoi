#!/usr/bin/env python3
"""Generate ER diagram SVG for 7 database tables (图5.4 数据库ER图).

Tables: user, admin_user, api_key, task, task_detail, task_detail_mark, model
Color scheme:
  - 认证组 (user, api_key) = blue (#2563eb)
  - 管理员 (admin_user)    = gray (#6b7280)
  - 业务组 (task, task_detail) = purple (#7c3aed)
  - 辅助组 (task_detail_mark) = green (#16a34a)
  - 模型组 (model)         = orange (#ea580c)
"""

import os


# -- Fixed table definitions --------------------------------------------------

TABLES = {
    "user": {
        "x": 60, "y": 50, "w": 150, "h": 128,
        "fields": [
            ("id", "PK"), ("name", ""), ("email", ""),
            ("password_hash", ""), ("created_at", ""),
        ],
        "color": "#2563eb", "fill": "#eff6ff", "group": "auth",
    },
    "task": {
        "x": 310, "y": 50, "w": 180, "h": 218,
        "fields": [
            ("id", "PK"), ("user_id", "FK"), ("model_id", "FK"),
            ("name", ""), ("task_type", ""), ("total_count", ""),
            ("processed_count", ""), ("status", ""), ("created_at", ""),
            ("completed_at", ""),
        ],
        "color": "#7c3aed", "fill": "#f5f3ff", "group": "business",
    },
    "model": {
        "x": 590, "y": 50, "w": 160, "h": 182,
        "fields": [
            ("id", "PK"), ("name", ""), ("description", ""),
            ("endpoint_url", ""), ("status", ""), ("batch_size", ""),
            ("created_at", ""), ("updated_at", ""),
        ],
        "color": "#ea580c", "fill": "#fff7ed", "group": "model",
    },
    "admin_user": {
        "x": 60, "y": 310, "w": 160, "h": 146,
        "fields": [
            ("id", "PK"), ("name", ""), ("email", ""),
            ("password_hash", ""), ("role", ""), ("created_at", ""),
        ],
        "color": "#6b7280", "fill": "#f9fafb", "group": "admin",
    },
    "task_detail": {
        "x": 310, "y": 310, "w": 190, "h": 236,
        "fields": [
            ("id", "PK"), ("task_id", "FK"), ("name", ""),
            ("opt_image_url", ""), ("sar_image_url", ""), ("result_url", ""),
            ("result_heatmap_url", ""), ("status", ""), ("error_message", ""),
            ("created_at", ""), ("completed_at", ""),
        ],
        "color": "#7c3aed", "fill": "#f5f3ff", "group": "business",
    },
    "api_key": {
        "x": 60, "y": 590, "w": 150, "h": 146,
        "fields": [
            ("id", "PK"), ("user_id", "FK"), ("key_value", ""),
            ("name", ""), ("status", ""), ("created_at", ""),
        ],
        "color": "#2563eb", "fill": "#eff6ff", "group": "auth",
    },
    "task_detail_mark": {
        "x": 310, "y": 590, "w": 200, "h": 146,
        "fields": [
            ("id", "PK"), ("task_detail_id", "FK"), ("task_id", "FK"),
            ("marked_by", "FK"), ("remark", ""), ("created_at", ""),
        ],
        "color": "#16a34a", "fill": "#f0fdf4", "group": "aux",
    },
}

# Relationships: (from, to, from_card, to_card)
RELATIONSHIPS = [
    ("user", "task", "1", "*"),
    ("model", "task", "1", "*"),
    ("task", "task_detail", "1", "*"),
    ("task_detail", "task_detail_mark", "1", "*"),
    ("user", "api_key", "1", "*"),
    ("admin_user", "task_detail_mark", "1", "*"),
]

# L-shaped connection points (from_x, from_y, to_x, to_y)
# Pre-computed to avoid crossing any node box.
CONNECTION_POINTS = {
    ("user", "task"):               (210, 114, 310, 159),   # right-left
    ("model", "task"):              (590, 141, 490, 159),   # left-right (reversed)
    ("task", "task_detail"):        (400, 268, 405, 310),   # bottom-top
    ("task_detail", "task_detail_mark"): (405, 546, 410, 590),  # bottom-top
    ("user", "api_key"):            (135, 178, 135, 590),   # bottom-top (route left)
    ("admin_user", "task_detail_mark"): (220, 383, 310, 663),  # right-left
}


def _emit_table(name, t):
    """Emit SVG elements for one table entity box."""
    x, y, w, h = t["x"], t["y"], t["w"], t["h"]
    color, fill = t["color"], t["fill"]
    lines = []
    lines.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
                 f'fill="{fill}" stroke="{color}" stroke-width="1.5"/>')
    lines.append(f'  <line x1="{x}" y1="{y + 26}" x2="{x + w}" y2="{y + 26}" '
                 f'stroke="{color}" stroke-width="1.2"/>')
    lines.append(f'  <text x="{x + w / 2}" y="{y + 20}" text-anchor="middle" '
                 f'font-size="13px" font-weight="700" fill="#111827">{name}</text>')
    for i, (fname, ftype) in enumerate(t["fields"]):
        fy = y + 36 + i * 18
        bold = "700" if ftype == "PK" else "400"
        display = f"{fname} ({ftype})" if ftype else fname
        lines.append(f'  <text x="{x + 12}" y="{fy}" font-size="11px" '
                     f'font-weight="{bold}" fill="#1f2937">{display}</text>')
    return lines


def _emit_connection(frm, to, card_from, card_to):
    """Emit L-shaped polyline for one relationship."""
    x1, y1, x2, y2 = CONNECTION_POINTS[(frm, to)]
    lines = []

    # Route selection
    if frm == "user" and to == "api_key":
        # Route around admin_user: go left then down
        pts = f"{x1},{y1} {x1},{280} 30,{280} 30,{y2} {x2},{y2}"
    elif x1 > x2:
        # Left-to-right reversed: model→task
        mid_x = (x1 + x2) / 2
        pts = f"{x1},{y1} {mid_x},{y1} {mid_x},{y2} {x2},{y2}"
    elif y2 - y1 > 100:
        # Long vertical: admin_user→task_detail_mark
        mid_x = 270
        pts = f"{x1},{y1} {mid_x},{y1} {mid_x},{y2} {x2},{y2}"
    elif abs(y2 - y1) < 5:
        # Nearly horizontal
        pts = f"{x1},{y1} {x2},{y2}"
    else:
        # Short vertical with small L
        mid_y = (y1 + y2) / 2
        if abs(x1 - x2) < 10:
            pts = f"{x1},{y1} {x1},{mid_y} {x2},{mid_y} {x2},{y2}"
        else:
            mid_y = (y1 + y2) / 2
            pts = f"{x1},{y1} {x1},{mid_y} {x2},{mid_y} {x2},{y2}"

    lines.append(f'  <polyline points="{pts}" fill="none" stroke="#6b7280" '
                 f'stroke-width="1.2" marker-end="url(#arr-gray)"/>')

    # Cardinality labels near endpoints
    lines.append(f'  <text x="{x1 + 8}" y="{y1 - 6}" font-size="12px" '
                 f'font-weight="600" fill="#6b7280">{card_from}</text>')
    lines.append(f'  <text x="{x2 + 8}" y="{y2 - 6}" font-size="12px" '
                 f'font-weight="600" fill="#6b7280">{card_to}</text>')
    return lines


def generate_er_diagram():
    canvas_w, canvas_h = 1010, 796
    out = []

    # SVG header
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {canvas_w} {canvas_h}" '
              f'width="{canvas_w}" height="{canvas_h}">')
    out.append('  <style>')
    out.append('    text { font-family: "Helvetica Neue", Helvetica, Arial, '
               '"PingFang SC", "Microsoft YaHei", sans-serif; }')
    out.append('  </style>')

    # Arrow markers
    out.append('  <defs>')
    for mid, fill in [("arr-blue", "#2563eb"), ("arr-purple", "#7c3aed"),
                      ("arr-green", "#16a34a"), ("arr-gray", "#6b7280"),
                      ("arr-orange", "#ea580c")]:
        out.append(f'    <marker id="{mid}" markerWidth="10" markerHeight="7" '
                   f'refX="9" refY="3.5" orient="auto">')
        out.append(f'      <polygon points="0 0, 10 3.5, 0 7" fill="{fill}"/>')
        out.append('    </marker>')
    out.append('  </defs>')

    # Background
    out.append(f'  <rect width="{canvas_w}" height="{canvas_h}" fill="#ffffff"/>')

    # Tables
    for name, t in TABLES.items():
        out.extend(_emit_table(name, t))

    # Relationships
    for frm, to, c1, c2 in RELATIONSHIPS:
        out.extend(_emit_connection(frm, to, c1, c2))

    # Legend (bottom-right)
    out.append(f'  <g transform="translate(770,596)">')
    out.append('    <rect x="0" y="0" width="220" height="190" rx="8" '
               'fill="#ffffff" stroke="#d1d5db" stroke-width="1"/>')
    out.append('    <text x="110" y="22" text-anchor="middle" font-size="13px" '
               'font-weight="600" fill="#374151">ER 图例</text>')

    legend_items = [
        ("认证组", "#2563eb", "#eff6ff", "user / api_key"),
        ("管理员", "#6b7280", "#f9fafb", "admin_user"),
        ("业务组", "#7c3aed", "#f5f3ff", "task / detail"),
        ("辅助组", "#16a34a", "#f0fdf4", "detail_mark"),
        ("模型组", "#ea580c", "#fff7ed", "model"),
    ]
    for i, (label, color, fcolor, desc) in enumerate(legend_items):
        ly = 38 + i * 26
        out.append(f'    <rect x="12" y="{ly}" width="24" height="16" rx="4" '
                   f'fill="{fcolor}" stroke="{color}" stroke-width="1.2"/>')
        out.append(f'    <text x="44" y="{ly + 12}" font-size="12px" '
                   f'font-weight="600" fill="{color}">{label}</text>')
        out.append(f'    <text x="100" y="{ly + 12}" font-size="11px" '
                   f'fill="#6b7280">{desc}</text>')

    out.append('    <text x="12" y="180" font-size="11px" '
               'fill="#6b7280">1 = 一端, * = 多端</text>')
    out.append('  </g>')
    out.append('</svg>')

    return "\n".join(out)


def main():
    svg_content = generate_er_diagram()
    output_path = os.path.join(os.path.dirname(__file__), "..", "output", "diagrams", "er_diagram.svg")
    output_path = os.path.normpath(output_path)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg_content)

    print(f"ER diagram SVG generated: {output_path}")


if __name__ == "__main__":
    main()
