#!/usr/bin/env python3
"""Generate single_detection_flow.svg -- Figure 5.5

Cross-modal flood change detection flow diagram.

Color scheme:
  - User / Frontend  = blue  (#91d5ff stroke, #f0f5ff lane)
  - Business / Backend = purple (#d3adf7 stroke, #f9f0ff lane)
  - Model / Inference = orange (#ffd591 stroke, #fff7e6 lane)
"""

import os

# ---------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------
WHITE = "#ffffff"
TEXT = "#111827"
SUB_TEXT = "#6b7280"

# Arrow / connection colors
FLOW = "#5a5a5a"
REST = "#c02660"
WS = "#4b5563"
HTTP = "#c2410c"

# Node stroke colors by lane
BLUE_STROKE = "#91d5ff"
PURPLE_STROKE = "#d3adf7"
ORANGE_STROKE = "#ffd591"

FONT = '"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Microsoft YaHei", sans-serif'

# ---------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------
W, H = 960, 800

# ---------------------------------------------------------------------------
# Node definitions: (id, x, y, w, h, label, stroke, sub_label)
# ---------------------------------------------------------------------------
nodes = [
    # ---- User lane (blue) ----
    ("upload",       130, 103, 140, 44, "上传影像对",       BLUE_STROKE, "灾前光学 + 灾后SAR"),
    ("validate",     290, 103, 120, 44, "校验格式与大小",   BLUE_STROKE, None),
    ("select",       430, 103, 130, 44, "选择模型并提交",   BLUE_STROKE, "POST /api/task"),
    ("ws_conn",      580, 103, 130, 44, "建立WebSocket连接", BLUE_STROKE, "/ws/tasks/{id}"),
    ("display",      770, 103, 130, 44, "展示检测结果",     BLUE_STROKE, "变化掩码 + 热力图"),
    # ---- Business lane (purple) ----
    ("task_create",  290, 333, 130, 44, "创建任务记录",       PURPLE_STROKE, "状态: PENDING"),
    ("dispatch",     440, 333, 130, 44, "异步推理调度",       PURPLE_STROKE, "获取路径与配置"),
    ("save_db",      590, 333, 150, 44, "保存结果并更新数据库", PURPLE_STROKE, None),
    ("ws_notify",    770, 333, 140, 44, "推送完成通知",       PURPLE_STROKE, "WebSocket"),
    # ---- Model lane (orange) ----
    ("load_model",   250, 563, 150, 44, "加载预训练权重",     ORANGE_STROKE, "config.yaml + best.pt"),
    ("inference",    420, 563, 140, 44, "预处理与推理",       ORANGE_STROKE, "256x256, normalize"),
    ("return_result", 590, 563, 160, 44, "返回变化掩码与热力图", ORANGE_STROKE, None),
]

# ---------------------------------------------------------------------------
# Within-lane edges (horizontal, right->left of adjacent nodes)
# ---------------------------------------------------------------------------
within_edges = [
    ("upload",      "validate"),
    ("validate",    "select"),
    ("select",      "ws_conn"),
    ("task_create", "dispatch"),
    ("dispatch",    "save_db"),
    ("load_model",  "inference"),
    ("inference",   "return_result"),
]

# ---------------------------------------------------------------------------
# Cross-lane edges: (path_d, color, label, dashed, label_x, label_y)
# ---------------------------------------------------------------------------
cross_edges = [
    # select(bottom) -> task_create(top)  REST API
    ("M495,147 L495,250 L355,250 L355,333", REST, "RESTful API", False, 425, 242),
    # dispatch(bottom) -> load_model(top)  HTTP
    ("M505,377 L505,490 L325,490 L325,563", HTTP, "HTTP", False, 415, 483),
    # return_result(top) -> save_db(bottom)  HTTP
    ("M670,563 L665,377", HTTP, "HTTP", False, 686, 475),
    # ws_notify(top) -> display(bottom)  WebSocket
    ("M840,333 L835,147", WS, "WebSocket", True, 878, 243),
]

# ---------------------------------------------------------------------------
# Marker ID mapping
# ---------------------------------------------------------------------------
MARKER = {FLOW: "a-flow", REST: "a-rest", WS: "a-ws", HTTP: "a-http"}


def _node(nid: str):
    for n in nodes:
        if n[0] == nid:
            return n
    raise KeyError(nid)


def build_svg() -> str:
    parts: list[str] = []
    p = parts.append

    # ---- header ----
    p(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    p(f'  <style>text {{ font-family: {FONT}; }}</style>')
    p('  <defs>')
    for mid, color in MARKER.items():
        p(f'    <marker id="{mid}" viewBox="0 0 10 7" refX="9" refY="3.5" markerWidth="10" markerHeight="7" orient="auto">')
        p(f'      <path d="M0,0 L10,3.5 L0,7 Z" fill="{color}"/>')
        p('    </marker>')
    p('  </defs>')

    # ---- white background ----
    p(f'  <rect width="{W}" height="{H}" fill="{WHITE}"/>')

    # ---- swim-lane backgrounds ----
    p('  <rect x="110" y="30"  width="830" height="200" rx="6" fill="#f0f5ff" stroke="#adc6ff" stroke-width="1" stroke-dasharray="6,3"/>')
    p('  <rect x="110" y="250" width="830" height="220" rx="6" fill="#f9f0ff" stroke="#d3adf7" stroke-width="1" stroke-dasharray="6,3"/>')
    p('  <rect x="110" y="490" width="830" height="200" rx="6" fill="#fff7e6" stroke="#ffd591" stroke-width="1" stroke-dasharray="6,3"/>')

    # ---- lane labels ----
    p('  <text x="126" y="52"  fill="#1d4ed8" font-size="14" font-weight="600">用户端</text>')
    p('  <text x="126" y="272" fill="#7c3aed" font-size="14" font-weight="600">业务层</text>')
    p('  <text x="126" y="512" fill="#d97706" font-size="14" font-weight="600">模型服务层</text>')

    # ---- lane separators ----
    p('  <line x1="110" y1="230" x2="940" y2="230" stroke="#d0d0d0" stroke-width="1" stroke-dasharray="6,4"/>')
    p('  <line x1="110" y1="470" x2="940" y2="470" stroke="#d0d0d0" stroke-width="1" stroke-dasharray="6,4"/>')

    # ---- within-lane edges ----
    for fid, tid in within_edges:
        s = _node(fid)
        d = _node(tid)
        x1, y1 = s[1] + s[3], s[2] + s[4] / 2   # right-center of source
        x2, y2 = d[1],        d[2] + d[4] / 2    # left-center of dest
        p(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{FLOW}" stroke-width="1.5" marker-end="url(#a-flow)"/>')

    # ---- cross-lane edges ----
    for path_d, color, label, dashed, lx, ly in cross_edges:
        dash = ' stroke-dasharray="6,4"' if dashed else ''
        mid = MARKER.get(color, "a-flow")
        p(f'  <path d="{path_d}" fill="none" stroke="{color}" stroke-width="1.5"{dash} marker-end="url(#{mid})"/>')
        if label:
            p(f'  <rect x="{lx - 32}" y="{ly - 10}" width="64" height="14" rx="3" fill="{WHITE}"/>')
            p(f'  <text x="{lx}" y="{ly}" text-anchor="middle" fill="{color}" font-size="10">{label}</text>')

    # ---- nodes ----
    for nid, x, y, w, h, label, stroke, sub in nodes:
        p(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{WHITE}" stroke="{stroke}" stroke-width="1.5"/>')
        if sub:
            cy1 = y + h / 2 - 8
            cy2 = y + h / 2 + 8
            p(f'  <text x="{x + w / 2}" y="{cy1}" text-anchor="middle" fill="{TEXT}" font-size="13" font-weight="600">{label}</text>')
            p(f'  <text x="{x + w / 2}" y="{cy2}" text-anchor="middle" fill="{SUB_TEXT}" font-size="10">{sub}</text>')
        else:
            p(f'  <text x="{x + w / 2}" y="{y + h / 2 + 4}" text-anchor="middle" fill="{TEXT}" font-size="13" font-weight="600">{label}</text>')

    # ---- legend (bottom-right) ----
    lx, ly = 700, 708
    p(f'  <g transform="translate({lx},{ly})">')
    p(f'    <rect x="0" y="0" width="240" height="80" rx="6" fill="{WHITE}" stroke="#d1d5db" stroke-width="1"/>')
    p('    <text x="12" y="18" fill="#374151" font-size="12" font-weight="600">图例</text>')
    # row 1
    p(f'    <line x1="12" y1="36" x2="42" y2="36" stroke="{FLOW}" stroke-width="1.5" marker-end="url(#a-flow)"/>')
    p(f'    <text x="50" y="40" fill="{SUB_TEXT}" font-size="11">默认流程</text>')
    p(f'    <line x1="116" y1="36" x2="146" y2="36" stroke="{REST}" stroke-width="1.5" marker-end="url(#a-rest)"/>')
    p(f'    <text x="154" y="40" fill="{SUB_TEXT}" font-size="11">RESTful API</text>')
    # row 2
    p(f'    <line x1="12" y1="56" x2="42" y2="56" stroke="{WS}" stroke-width="1.5" stroke-dasharray="6,4" marker-end="url(#a-ws)"/>')
    p(f'    <text x="50" y="60" fill="{SUB_TEXT}" font-size="11">WebSocket</text>')
    p(f'    <line x1="116" y1="56" x2="146" y2="56" stroke="{HTTP}" stroke-width="1.5" marker-end="url(#a-http)"/>')
    p(f'    <text x="154" y="60" fill="{SUB_TEXT}" font-size="11">HTTP 模型调用</text>')
    # lane color indicators
    p(f'    <rect x="12"  y="66" width="10" height="8" rx="2" fill="#f0f5ff" stroke="#adc6ff" stroke-width="0.5"/>')
    p(f'    <text x="26"  y="74" fill="{SUB_TEXT}" font-size="10">用户</text>')
    p(f'    <rect x="68"  y="66" width="10" height="8" rx="2" fill="#f9f0ff" stroke="#d3adf7" stroke-width="0.5"/>')
    p(f'    <text x="82"  y="74" fill="{SUB_TEXT}" font-size="10">业务</text>')
    p(f'    <rect x="124" y="66" width="10" height="8" rx="2" fill="#fff7e6" stroke="#ffd591" stroke-width="0.5"/>')
    p(f'    <text x="138" y="74" fill="{SUB_TEXT}" font-size="10">模型</text>')
    p('  </g>')

    p('</svg>')
    return "\n".join(parts)


def main():
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "diagrams")
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "single_detection_flow.svg")
    svg = build_svg()
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated: {os.path.abspath(out_file)}")


if __name__ == "__main__":
    main()
