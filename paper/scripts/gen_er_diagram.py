#!/usr/bin/env python3
"""Generate ER diagram SVG with entity-relationship notation.

Tables: user, admin_user, api_key, task, task_detail, task_detail_mark, model
Notation: underlined PK, (FK) label, entity-to-entity lines with cardinality labels.
"""

import os


# -- Entity definitions --------------------------------------------------------

ENTITIES = {
    "user": {
        "x": 50, "y": 79, "w": 180, "h": 220,
        "fields": [
            ("id", "PK"), ("name", ""), ("first_name", ""),
            ("last_name", ""), ("email", ""), ("password_hash", ""),
            ("avatar_url", ""), ("created_at", ""), ("updated_at", ""),
        ],
        "color": "#2563eb", "fill": "#eff6ff",
    },
    "api_key": {
        "x": 50, "y": 349, "w": 180, "h": 200,
        "fields": [
            ("id", "PK"), ("user_id", "FK"), ("key_value", ""),
            ("name", ""), ("status", ""), ("created_at", ""),
            ("expires_at", ""), ("last_used_at", ""),
        ],
        "color": "#2563eb", "fill": "#eff6ff",
    },
    "admin_user": {
        "x": 50, "y": 599, "w": 180, "h": 200,
        "fields": [
            ("id", "PK"), ("name", ""), ("email", ""),
            ("password_hash", ""), ("avatar_url", ""), ("role", ""),
            ("created_at", ""), ("updated_at", ""),
        ],
        "color": "#2563eb", "fill": "#eff6ff",
    },
    "model": {
        "x": 770, "y": 84, "w": 180, "h": 200,
        "fields": [
            ("id", "PK"), ("name", ""), ("description", ""),
            ("endpoint_url", ""), ("status", ""), ("batch_size", ""),
            ("created_at", ""), ("updated_at", ""),
        ],
        "color": "#ea580c", "fill": "#fff7ed",
    },
    "task": {
        "x": 400, "y": 70, "w": 200, "h": 240,
        "fields": [
            ("id", "PK"), ("user_id", "FK"), ("model_id", "FK"),
            ("name", ""), ("task_type", ""), ("total_count", ""),
            ("processed_count", ""), ("status", ""), ("created_at", ""),
            ("completed_at", ""),
        ],
        "color": "#7c3aed", "fill": "#f5f3ff",
    },
    "task_detail": {
        "x": 400, "y": 360, "w": 200, "h": 260,
        "fields": [
            ("id", "PK"), ("task_id", "FK"), ("name", ""),
            ("opt_image_url", ""), ("sar_image_url", ""), ("result_url", ""),
            ("result_heatmap_url", ""), ("status", ""), ("error_message", ""),
            ("created_at", ""), ("completed_at", ""),
        ],
        "color": "#7c3aed", "fill": "#f5f3ff",
    },
    "task_detail_mark": {
        "x": 400, "y": 670, "w": 200, "h": 160,
        "fields": [
            ("id", "PK"), ("task_detail_id", "FK"), ("task_id", "FK"),
            ("marked_by", "FK"), ("remark", ""), ("created_at", ""),
        ],
        "color": "#ea580c", "fill": "#fff7ed",
    },
}

# -- Relationships: (entity1, side1, entity2, side2, name, card1, card2)

RELATIONSHIPS = [
    ("user", "bottom", "api_key", "top", "1", "N"),
    ("user", "right", "task", "left", "1", "N"),
    ("model", "left", "task", "right", "1", "N"),
    ("task", "bottom", "task_detail", "top", "1", "N"),
    ("task_detail", "bottom", "task_detail_mark", "top", "1", "1"),
    ("admin_user", "right", "task_detail_mark", "left", "1", "N"),
]


# -- SVG helpers ---------------------------------------------------------------

def _entity_anchor(name, side):
    """Return (x, y) anchor point on entity border."""
    e = ENTITIES[name]
    x, y, w, h = e["x"], e["y"], e["w"], e["h"]
    cx, cy = x + w / 2, y + h / 2
    if side == "top":
        return (cx, y)
    if side == "bottom":
        return (cx, y + h)
    if side == "left":
        return (x, cy)
    if side == "right":
        return (x + w, cy)
    return (cx, cy)


def _emit_entity(name, e):
    """Emit SVG elements for one entity rectangle."""
    x, y, w, h = e["x"], e["y"], e["w"], e["h"]
    color, fill = e["color"], e["fill"]
    lines = []

    # Shadow
    lines.append(
        f'  <rect x="{x + 2}" y="{y + 2}" width="{w}" height="{h}" rx="8" '
        f'fill="#000000" opacity="0.04"/>'
    )

    # Main rect
    lines.append(
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{fill}" stroke="{color}" stroke-width="1.5"/>'
    )

    n = len(e["fields"])
    header_h = 30
    line_h = 20
    pad = h - header_h - n * line_h
    fy0 = y + header_h + pad // 2

    # Header background
    lines.append(
        f'  <rect x="{x}" y="{y}" width="{w}" height="{header_h}" rx="8" '
        f'fill="{color}" opacity="0.1"/>'
    )
    lines.append(
        f'  <rect x="{x}" y="{y + 8}" width="{w}" height="{header_h - 8}" '
        f'fill="{color}" opacity="0.1"/>'
    )

    # Separator line
    lines.append(
        f'  <line x1="{x}" y1="{y + header_h}" x2="{x + w}" y2="{y + header_h}" '
        f'stroke="{color}" stroke-width="1.5"/>'
    )

    # Title
    lines.append(
        f'  <text x="{x + w / 2}" y="{y + 21}" text-anchor="middle" '
        f'font-size="14px" font-weight="700" fill="{color}">{name}</text>'
    )

    # Fields
    for i, (fname, ftype) in enumerate(e["fields"]):
        fy = fy0 + 13 + i * line_h
        if ftype == "PK":
            display = fname
            weight = "700"
            fcolor = color
            lines.append(
                f'  <text x="{x + 12}" y="{fy}" font-size="14px" '
                f'font-weight="{weight}" fill="{fcolor}" text-decoration="underline">{display}</text>'
            )
        elif ftype == "FK":
            display = f"{fname}  (FK)"
            weight = "400"
            fcolor = "#6b7280"
            lines.append(
                f'  <text x="{x + 12}" y="{fy}" font-size="14px" '
                f'font-weight="{weight}" fill="{fcolor}">{display}</text>'
            )
        else:
            display = fname
            weight = "400"
            fcolor = "#1f2937"
            lines.append(
                f'  <text x="{x + 12}" y="{fy}" font-size="14px" '
                f'font-weight="{weight}" fill="{fcolor}">{display}</text>'
            )

    return lines


def _card_pos(x1, y1, x2, y2, is_start):
    """Compute cardinality label position offset away from the entity edge."""
    if is_start:
        # Near (x1, y1) — offset away from entity1
        if abs(x2 - x1) > abs(y2 - y1):
            tx = x1 + (15 if x2 > x1 else -15)
            ty = y1
        else:
            tx = x1 + 10  # shift right for vertical lines
            ty = y1 + (15 if y2 > y1 else -15)
    else:
        # Near (x2, y2) — offset away from entity2 (reverse direction)
        if abs(x2 - x1) > abs(y2 - y1):
            tx = x2 + (-15 if x2 > x1 else 15)
            ty = y2
        else:
            tx = x2 + 10  # shift right for vertical lines
            ty = y2 + (-15 if y2 > y1 else 15)
    return (tx, ty)


# -- Main generator ------------------------------------------------------------

def generate_er_diagram():
    canvas_w, canvas_h = 1000, 900
    out = []

    # Header
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {canvas_w} {canvas_h}" '
        f'width="{canvas_w}" height="{canvas_h}">'
    )
    out.append("  <style>")
    out.append(
        '    text { font-family: "Helvetica Neue", Helvetica, Arial, '
        '"PingFang SC", "Microsoft YaHei", sans-serif; }'
    )
    out.append("  </style>")

    # Background
    out.append(f'  <rect width="{canvas_w}" height="{canvas_h}" fill="#ffffff"/>')

    # Entities
    for name, e in ENTITIES.items():
        out.extend(_emit_entity(name, e))

    # Relationships: straight lines with cardinality labels
    for e1, side1, e2, side2, c1, c2 in RELATIONSHIPS:
        color = ENTITIES[e1]["color"]
        a1 = _entity_anchor(e1, side1)
        a2 = _entity_anchor(e2, side2)

        # Align horizontal connections (left↔right) at vertical midpoint
        if side1 in ("left", "right") and side2 in ("left", "right"):
            avg_y = (a1[1] + a2[1]) / 2
            a1 = (a1[0], avg_y)
            a2 = (a2[0], avg_y)

        # Straight line between entities
        out.append(
            f'  <line x1="{a1[0]}" y1="{a1[1]}" x2="{a2[0]}" y2="{a2[1]}" '
            f'stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>'
        )

        # Cardinality c1 near entity1
        tx1, ty1 = _card_pos(a1[0], a1[1], a2[0], a2[1], is_start=True)
        out.append(
            f'  <text x="{tx1}" y="{ty1}" text-anchor="middle" '
            f'font-size="14px" font-weight="700" fill="{color}">{c1}</text>'
        )

        # Cardinality c2 near entity2
        tx2, ty2 = _card_pos(a1[0], a1[1], a2[0], a2[1], is_start=False)
        out.append(
            f'  <text x="{tx2}" y="{ty2}" text-anchor="middle" '
            f'font-size="14px" font-weight="700" fill="{color}">{c2}</text>'
        )

    # Legend (bottom-right)
    out.append('  <g transform="translate(770, 530)">')
    out.append(
        '    <rect x="0" y="0" width="180" height="150" rx="4" '
        'fill="#ffffff" stroke="#d1d5db" stroke-width="1"/>'
    )
    out.append('    <text x="12" y="20" font-size="14px" font-weight="700" fill="#374151">图例</text>')
    out.append('    <rect x="12" y="32" width="10" height="10" rx="1" fill="#eff6ff" stroke="#2563eb" stroke-width="1"/>')
    out.append('    <text x="28" y="42" font-size="14px" fill="#2563eb" font-weight="600">认证</text>')
    out.append('    <rect x="12" y="52" width="10" height="10" rx="1" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1"/>')
    out.append('    <text x="28" y="62" font-size="14px" fill="#7c3aed" font-weight="600">业务</text>')
    out.append('    <rect x="12" y="72" width="10" height="10" rx="1" fill="#fff7ed" stroke="#ea580c" stroke-width="1"/>')
    out.append('    <text x="28" y="82" font-size="14px" fill="#ea580c" font-weight="600">辅助</text>')
    out.append('    <text x="12" y="100" font-size="14px" fill="#1f2937"><tspan text-decoration="underline" font-weight="700">字段</tspan> = 主键</text>')
    out.append('    <text x="12" y="120" font-size="14px" fill="#1f2937">字段(FK) = 外键</text>')
    out.append("  </g>")

    out.append("</svg>")
    return "\n".join(out)


def main():
    svg_content = generate_er_diagram()
    output_path = os.path.join(
        os.path.dirname(__file__), "..", "output", "diagrams", "er_diagram.svg"
    )
    output_path = os.path.normpath(output_path)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg_content)

    print(f"ER diagram SVG generated: {output_path}")


if __name__ == "__main__":
    main()
