import os
import subprocess
import textwrap

OUT_DIR = os.path.join(os.path.dirname(__file__), "output", "diagrams")
RSVG = os.path.join(os.path.dirname(__file__), "rsvg", "rsvg-convert.exe")

os.makedirs(OUT_DIR, exist_ok=True)

# Style 1: Flat Icon (from fireworks-tech-graph skill)
FONT_FAMILY = "'Helvetica Neue', Helvetica, Arial, 'PingFang SC', 'Microsoft YaHei', 'Microsoft JhengHei', 'SimHei', sans-serif"
BG = "#ffffff"
NODE_FILL = "#ffffff"
NODE_STROKE = "#d1d5db"
NODE_RADIUS = 8
TEXT_PRIMARY = "#111827"
TEXT_SECONDARY = "#6b7280"
TEXT_MUTED = "#94a3b8"
TITLE_SIZE = 16
LABEL_SIZE = 14
SUBLABEL_SIZE = 12

ARROW_COLORS = {
    "control": "#7c3aed",
    "read": "#2563eb",
    "data": "#f97316",
    "async": "#7c3aed",
    "feedback": "#ef4444",
    "neutral": "#6b7280",
}
ARROW_WIDTH = 2.4

MARKER_SIZE = "10"
MARKER_HEIGHT = "7"
REF_X = "9"
REF_Y = "3.5"

SAFE_COUNTER = [0]

def save_svg(name, lines):
    global SAFE_COUNTER
    safe_name = f"tmp_{SAFE_COUNTER[0]:03d}"
    SAFE_COUNTER[0] += 1
    tmp_svg = os.path.join(OUT_DIR, f"{safe_name}.svg")
    tmp_png = os.path.join(OUT_DIR, f"{safe_name}.png")
    final_svg = os.path.join(OUT_DIR, f"{name}.svg")
    final_png = os.path.join(OUT_DIR, f"{name}.png")
    with open(tmp_svg, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    subprocess.run([RSVG, "-w", "1920", tmp_svg, "-o", tmp_png], check=True)
    os.replace(tmp_svg, final_svg)
    os.replace(tmp_png, final_png)
    print(f"Generated: {final_svg}, {final_png}")

def svg_start(w=960, h=600, title="", subtitle=""):
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '  <style>',
        f'    text {{ font-family: {FONT_FAMILY}; }}',
        '  </style>',
        '  <defs>',
    ]
    lines += [
        '    <filter id="shadowSoft" x="-20%" y="-20%" width="140%" height="160%">',
        '      <feDropShadow dx="0" dy="3" stdDeviation="6" flood-color="#0f172a" flood-opacity="0.12"/>',
        '    </filter>',
    ]
    for key, color in ARROW_COLORS.items():
        mid = f"arrow-{key}"
        lines += [
            f'    <marker id="{mid}" markerWidth="{MARKER_SIZE}" markerHeight="{MARKER_HEIGHT}" refX="{REF_X}" refY="{REF_Y}" orient="auto">',
            f'      <polygon points="0 0, 10 3.5, 0 7" fill="{color}"/>',
            '    </marker>',
        ]
    lines += ['  </defs>']
    lines.append(f'  <rect width="{w}" height="{h}" fill="{BG}"/>')
    # title and subtitle intentionally omitted
    return lines

def svg_end():
    return ['</svg>']

def node_rect(x, y, w, h, label, sublabel="", fill=NODE_FILL, stroke=NODE_STROKE, shadow=True, rx=NODE_RADIUS, text_color=TEXT_PRIMARY, sub_color=TEXT_SECONDARY):
    filter_attr = ' filter="url(#shadowSoft)"' if shadow else ''
    out = [f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{filter_attr}/>']
    cy = y + h/2
    if sublabel:
        out.append(f'  <text x="{x+w/2}" y="{cy-2}" text-anchor="middle" font-size="{LABEL_SIZE}px" font-weight="600" fill="{text_color}">{label}</text>')
        out.append(f'  <text x="{x+w/2}" y="{cy+16}" text-anchor="middle" font-size="{SUBLABEL_SIZE}px" font-weight="500" fill="{sub_color}">{sublabel}</text>')
    else:
        out.append(f'  <text x="{x+w/2}" y="{cy+5}" text-anchor="middle" font-size="{LABEL_SIZE}px" font-weight="600" fill="{text_color}">{label}</text>')
    return "\n".join(out)

def node_ellipse(cx, cy, rx, ry, label, fill="#eff6ff", stroke="#bfdbfe", text_color=TEXT_PRIMARY):
    out = [f'  <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>']
    out.append(f'  <text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="{LABEL_SIZE}px" font-weight="600" fill="{text_color}">{label}</text>')
    return "\n".join(out)

def node_diamond(cx, cy, w, h, label, fill="#fef3c7", stroke="#f59e0b", text_color="#78350f"):
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    out = [f'  <polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>']
    out.append(f'  <text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="{SUBLABEL_SIZE}px" font-weight="600" fill="{text_color}">{label}</text>')
    return "\n".join(out)

def actor_figure(x, y, label, color="#374151"):
    out = [
        f'  <circle cx="{x}" cy="{y-30}" r="8" fill="none" stroke="{color}" stroke-width="1.5"/>',
        f'  <line x1="{x}" y1="{y-22}" x2="{x}" y2="{y-5}" stroke="{color}" stroke-width="1.5"/>',
        f'  <line x1="{x-12}" y1="{y-15}" x2="{x+12}" y2="{y-15}" stroke="{color}" stroke-width="1.5"/>',
        f'  <line x1="{x}" y1="{y-5}" x2="{x-8}" y2="{y+8}" stroke="{color}" stroke-width="1.5"/>',
        f'  <line x1="{x}" y1="{y-5}" x2="{x+8}" y2="{y+8}" stroke="{color}" stroke-width="1.5"/>',
        f'  <text x="{x}" y="{y+22}" text-anchor="middle" font-size="13px" font-weight="500" fill="{color}">{label}</text>',
    ]
    return "\n".join(out)

def cylinder(x, y, w, h, label, fill=NODE_FILL, stroke=NODE_STROKE):
    ry = 10
    out = [
        f'  <path d="M {x} {y+ry} A {w/2} {ry} 0 0 0 {x+w} {y+ry} L {x+w} {y+h-ry} A {w/2} {ry} 0 0 1 {x} {y+h-ry} Z" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
        f'  <ellipse cx="{x+w/2}" cy="{y+ry}" rx="{w/2}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
        f'  <text x="{x+w/2}" y="{y+h/2+5}" text-anchor="middle" font-size="{LABEL_SIZE}px" font-weight="600" fill="{TEXT_PRIMARY}">{label}</text>',
    ]
    return "\n".join(out)

def cloud_shape(x, y, w, h, label, fill="#dbeafe", stroke="#3b82f6"):
    cx, cy = x + w/2, y + h/2
    d = (f"M {cx-40} {cy+10} C {cx-50} {cy-20} {cx-30} {cy-30} {cx-10} {cy-25} "
         f"C {cx-5} {cy-45} {cx+25} {cy-45} {cx+35} {cy-25} "
         f"C {cx+55} {cy-25} {cx+60} {cy+5} {cx+40} {cy+15} "
         f"C {cx+35} {cy+35} {cx+5} {cy+35} {cx-5} {cy+20} "
         f"C {cx-25} {cy+30} {cx-45} {cy+20} {cx-40} {cy+10} Z")
    out = [
        f'  <path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
        f'  <text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="{LABEL_SIZE}px" font-weight="600" fill="#1e3a8a">{label}</text>',
    ]
    return "\n".join(out)

def arrow_line(x1, y1, x2, y2, color_key="neutral", stroke_width=None, dash=None, label=""):
    color = ARROW_COLORS[color_key]
    sw = stroke_width if stroke_width else ARROW_WIDTH
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
    mid_id = f"arrow-{color_key}"
    out = [f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{dash_attr} marker-end="url(#{mid_id})"/>']
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        tw = len(label) * 7 + 8
        out.append(f'  <rect x="{mx-tw/2}" y="{my-10}" width="{tw}" height="18" fill="{BG}" opacity="0.94" rx="2"/>')
        out.append(f'  <text x="{mx}" y="{my+4}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">{label}</text>')
    return "\n".join(out)

def arrow_path(d, color_key="neutral", stroke_width=None, dash=None, label=""):
    color = ARROW_COLORS[color_key]
    sw = stroke_width if stroke_width else ARROW_WIDTH
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
    mid_id = f"arrow-{color_key}"
    out = [f'  <path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{dash_attr} marker-end="url(#{mid_id})"/>']
    return "\n".join(out)

def legend(x, y, items):
    out = []
    for i, (ck, lbl) in enumerate(items):
        ly = y + i * 22
        color = ARROW_COLORS[ck]
        out.append(f'  <line x1="{x}" y1="{ly}" x2="{x+24}" y2="{ly}" stroke="{color}" stroke-width="2.4" marker-end="url(#arrow-{ck})"/>')
        out.append(f'  <text x="{x+32}" y="{ly+4}" font-size="12px" font-weight="500" fill="{TEXT_SECONDARY}">{lbl}</text>')
    return "\n".join(out)

def wrap_label(text_str, max_chars=12):
    return textwrap.wrap(text_str, max_chars)


def gen_use_case():
    w, h = 960, 640
    lines = svg_start(w, h)
    # System boundary (centered, large, dashed)
    lines.append(f'  <rect x="180" y="40" width="600" height="580" rx="8" fill="#f9fafb" stroke="#d1d5db" stroke-width="1.5" stroke-dasharray="6 4"/>')

    # Actors as rounded rects (no stick figures)
    lines.append(node_rect(50, 280, 80, 60, "普通用户", "", fill="#dbeafe", stroke="#3b82f6", shadow=False, rx=8))
    lines.append(node_rect(830, 280, 80, 60, "系统管理员", "", fill="#fef3c7", stroke="#f59e0b", shadow=False, rx=8))

    # User use cases — left column, compact size
    user_uc = [
        (360, 90, "注册登录"),
        (360, 165, "跨模态变化检测"),
        (360, 240, "批量检测"),
        (360, 315, "任务历史查询"),
        (360, 390, "检测结果下载"),
        (360, 465, "API Key管理"),
        (360, 540, "国际化切换"),
    ]
    for ux, uy, txt in user_uc:
        lines.append(node_ellipse(ux, uy, 75, 22, txt, fill="#eff6ff", stroke="#3b82f6", text_color="#1e3a8a"))
        lines.append(arrow_line(130, 310, ux-75, uy, "neutral", stroke_width=1.2))

    # Admin use cases — right column
    admin_uc = [
        (600, 90, "管理员登录"),
        (600, 165, "平台数据概览"),
        (600, 240, "用户管理"),
        (600, 315, "任务管理"),
        (600, 390, "审查标记"),
        (600, 465, "标记记录管理"),
        (600, 540, "模型管理"),
    ]
    for ux, uy, txt in admin_uc:
        lines.append(node_ellipse(ux, uy, 75, 22, txt, fill="#fff7ed", stroke="#f59e0b", text_color="#78350f"))
        lines.append(arrow_line(830, 310, ux+75, uy, "neutral", stroke_width=1.2))

    lines += svg_end()
    save_svg("use_case", lines)


def gen_system_architecture():
    w, h = 960, 760
    lines = svg_start(w, h)

    # Layers (with dashed grouping containers)
    layers = [
        (80, 70, 800, 140, "表现层 (Presentation Layer)", "#eff6ff", "#3b82f6"),
        (80, 230, 800, 180, "业务层 (Business Layer)", "#f0fdf4", "#22c55e"),
        (80, 430, 800, 140, "模型服务层 (Model Service Layer)", "#fefce8", "#eab308"),
        (80, 590, 800, 110, "数据层 (Data Layer)", "#faf5ff", "#a855f7"),
    ]
    for lx, ly, lw, lh, lbl, fill, stroke in layers:
        lines.append(f'  <rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        lines.append(f'  <text x="{lx+12}" y="{ly+22}" font-size="13px" font-weight="700" fill="{stroke}">{lbl}</text>')

    # Presentation nodes
    lines.append(node_rect(140, 105, 240, 80, "用户端", "Vue 3 + TypeScript + Vite", fill="#ffffff", stroke="#3b82f6", shadow=True))
    lines.append(node_rect(580, 105, 240, 80, "管理端", "Vue 3 + TypeScript + Vite", fill="#ffffff", stroke="#3b82f6", shadow=True))

    # Business layer node
    lines.append(node_rect(140, 265, 720, 120, "Spring Boot WebFlux", "", fill="#ffffff", stroke="#22c55e", shadow=True))
    # Sub-components inside business layer
    sub_biz = [
        (180, 320, 130, 45, "JWT认证授权"),
        (340, 320, 130, 45, "WebSocket推送"),
        (500, 320, 130, 45, "WebClient异步调用"),
        (660, 320, 130, 45, "任务调度与状态机"),
    ]
    for sx, sy, sw, sh, slbl in sub_biz:
        lines.append(node_rect(sx, sy, sw, sh, slbl, "", fill="#f0fdf4", stroke="#22c55e", shadow=False, rx=4))

    # Model service
    lines.append(node_rect(140, 465, 720, 80, "Flask + PyTorch 模型推理服务", "BIT / FC-EF / DSIFN / HAFF", fill="#ffffff", stroke="#eab308", shadow=True))

    # Data layer
    lines.append(cylinder(340, 610, 280, 60, "MySQL 关系型数据库", fill="#ffffff", stroke="#a855f7"))

    # Inter-layer arrows with labels
    lines.append(arrow_line(260, 185, 260, 265, "read", label="REST API"))
    lines.append(arrow_line(700, 185, 700, 265, "read", label="WebSocket"))
    lines.append(arrow_line(480, 385, 480, 465, "data", label="HTTP"))
    lines.append(arrow_line(480, 545, 480, 610, "control", label="JPA / JDBC"))

    # Legend
    lines.append(legend(80, 720, [
        ("read", "REST API / WebSocket"),
        ("data", "HTTP 模型调用"),
        ("control", "数据持久化"),
    ]))

    lines += svg_end()
    save_svg("system_architecture", lines)


def gen_file_storage():
    w, h = 960, 560
    lines = svg_start(w, h)

    # Nodes
    nodes = [
        (100, 100, 140, 60, "用户上传", "#dbeafe", "#3b82f6"),
        (100, 220, 140, 60, "批量上传", "#dbeafe", "#3b82f6"),
        (380, 160, 160, 60, "FileService", "#fef3c7", "#f59e0b"),
        (660, 80, 170, 50, "/pictures/opt/", "#dcfce7", "#22c55e"),
        (660, 160, 170, 50, "/pictures/sar/", "#dcfce7", "#22c55e"),
        (660, 240, 170, 50, "uploads/temp/", "#fce7f3", "#ec4899"),
        (380, 340, 160, 60, "TaskSimulator", "#fef3c7", "#f59e0b"),
        (660, 330, 170, 50, "/pictures/result/", "#dcfce7", "#22c55e"),
        (660, 410, 170, 50, "/pictures/heatmap/", "#dcfce7", "#22c55e"),
        (100, 340, 140, 60, "用户客户端", "#dbeafe", "#3b82f6"),
    ]
    for x, y, bw, bh, lbl, fill, stroke in nodes:
        lines.append(node_rect(x, y, bw, bh, lbl, "", fill=fill, stroke=stroke, shadow=False, rx=6))

    # Arrows
    lines.append(arrow_line(170, 160, 170, 220, "neutral", stroke_width=1.2))
    lines.append(arrow_line(240, 130, 380, 175, "neutral", stroke_width=1.2))
    lines.append(arrow_line(240, 250, 380, 205, "neutral", stroke_width=1.2))

    lines.append(arrow_line(540, 175, 660, 105, "data", label="WebP"))
    lines.append(arrow_line(540, 190, 660, 185, "data", label="WebP"))
    lines.append(arrow_line(540, 205, 660, 265, "data", label="ZIP"))

    lines.append(arrow_line(460, 220, 460, 340, "neutral", stroke_width=1.2, label="读取"))

    lines.append(arrow_line(540, 355, 660, 355, "data", label="掩码"))
    lines.append(arrow_line(540, 370, 660, 435, "data", label="热力图"))

    lines.append(arrow_line(240, 370, 380, 370, "neutral", stroke_width=1.2, label="静态资源映射"))
    lines.append(arrow_line(170, 340, 170, 280, "neutral", stroke_width=1.2, dash="4 2", label="/pictures/**"))

    # Legend
    lines.append(legend(80, 500, [
        ("data", "数据写入 / 读取"),
        ("neutral", "控制流 / 静态访问"),
    ]))

    lines += svg_end()
    save_svg("file_storage", lines)


def gen_backend_components():
    w, h = 960, 700
    lines = svg_start(w, h)

    # JWT Filter (top)
    lines.append(node_rect(380, 50, 200, 40, "JWT认证过滤器", "", fill="#fee2e2", stroke="#ef4444", shadow=False, rx=6))

    # Controllers row (5 boxes, evenly spaced)
    ctrl_x = [110, 280, 450, 620, 790]
    ctrl_names = ["Auth", "Task", "Inference", "Admin", "Model"]
    for x, name in zip(ctrl_x, ctrl_names):
        lines.append(node_rect(x, 120, 120, 45, f"{name}Controller", "", fill="#dbeafe", stroke="#3b82f6", shadow=False, rx=6))
        lines.append(arrow_line(480, 90, x+60, 120, "neutral", stroke_width=1.2))

    # Services row (4 boxes)
    svc_x = [190, 370, 550, 730]
    svc_names = ["AuthService", "TaskService", "InferenceService", "FileService"]
    for x, name in zip(svc_x, svc_names):
        lines.append(node_rect(x, 210, 140, 42, name, "", fill="#fef3c7", stroke="#f59e0b", shadow=False, rx=6))

    # Controller -> Service (simplified connections)
    for cx in [170, 340, 510, 680, 850]:
        for sx in [260, 440, 620, 800]:
            if abs(cx - sx) < 220:
                lines.append(arrow_line(cx, 165, sx+70, 210, "neutral", stroke_width=1))

    # Repository
    lines.append(node_rect(340, 290, 280, 45, "Spring Data JPA Repository", "", fill="#e9d5ff", stroke="#a855f7", shadow=False, rx=6))
    for sx in [260, 440, 620, 800]:
        lines.append(arrow_line(sx+70, 252, 480, 290, "neutral", stroke_width=1.2))

    # DB
    lines.append(cylinder(380, 370, 200, 60, "MySQL Database", fill="#f3f4f6", stroke="#6b7280"))
    lines.append(arrow_line(480, 335, 480, 370, "control", label="JPA"))

    # Global Exception Handler (left side)
    lines.append(node_rect(80, 290, 160, 45, "全局异常处理器", "", fill="#fee2e2", stroke="#ef4444", shadow=False, rx=6))
    lines.append(arrow_line(160, 290, 160, 252, "feedback", dash="4 2"))

    # TaskProgressPublisher (right side)
    lines.append(node_rect(720, 290, 200, 45, "TaskProgressPublisher", "WebSocket推送", fill="#dcfce7", stroke="#22c55e", shadow=False, rx=6))
    lines.append(arrow_line(720, 312, 660, 252, "async", dash="4 2"))
    lines.append(arrow_line(820, 335, 820, 370, "read", label="客户端"))

    # Legend (right side)
    lines.append(legend(810, 480, [
        ("control", "数据持久化"),
        ("read", "WebSocket 推送"),
        ("async", "异步通知"),
        ("feedback", "异常处理"),
    ]))

    lines += svg_end()
    save_svg("backend_components", lines)


def gen_inference_pipeline():
    w, h = 960, 720
    lines = svg_start(w, h)

    # Input
    lines.append(node_rect(100, 50, 160, 50, "输入影像对", "opt + sar", fill="#dbeafe", stroke="#3b82f6"))
    # Preprocessing
    lines.append(node_rect(340, 50, 200, 50, "预处理", "缩放 256x256 / 归一化", fill="#fef3c7", stroke="#f59e0b"))
    lines.append(arrow_line(260, 75, 340, 75, "neutral"))

    # Model forward
    lines.append(node_rect(620, 50, 240, 50, "神经网络前向传播", "BIT / FC-EF / DSIFN / HAFF", fill="#fce7f3", stroke="#ec4899"))
    lines.append(arrow_line(540, 75, 620, 75, "neutral"))

    # Output logits
    lines.append(node_rect(420, 140, 180, 42, "输出 logits (2通道)", "", fill="#f3f4f6", stroke="#6b7280", shadow=False))
    lines.append(arrow_line(740, 100, 510, 140, "neutral"))

    # Branch 1: argmax -> mask
    lines.append(node_rect(260, 225, 180, 50, "argmax", "二值变化掩码", fill="#dbeafe", stroke="#3b82f6"))
    lines.append(arrow_line(460, 182, 350, 225, "neutral"))

    # Branch 2: softmax -> heatmap
    lines.append(node_rect(520, 225, 220, 50, "Softmax + Jet 映射", "概率热力图", fill="#fef3c7", stroke="#f59e0b"))
    lines.append(arrow_line(510, 182, 630, 225, "neutral"))

    # WebP encode
    lines.append(node_rect(260, 320, 180, 45, "WebP 编码", "", fill="#dcfce7", stroke="#22c55e"))
    lines.append(arrow_line(350, 275, 350, 320, "neutral"))
    lines.append(node_rect(520, 320, 220, 45, "WebP 编码", "", fill="#dcfce7", stroke="#22c55e"))
    lines.append(arrow_line(630, 275, 630, 320, "neutral"))

    # Return
    lines.append(node_rect(380, 410, 260, 45, "JSON / ZIP 返回业务层", "", fill="#e9d5ff", stroke="#a855f7"))
    lines.append(arrow_line(350, 365, 450, 410, "data"))
    lines.append(arrow_line(630, 365, 570, 410, "data"))

    # Cleanup
    lines.append(node_rect(720, 410, 200, 45, "推理结束", "卸载模型 + 释放显存", fill="#fee2e2", stroke="#ef4444"))
    lines.append(arrow_line(640, 432, 720, 432, "feedback", dash="5 3"))

    # Batch mode (dashed box)
    lines.append(f'  <rect x="80" y="520" width="780" height="50" rx="6" fill="none" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="6 4"/>')
    batch_steps = [
        (100, 532, 110, 26, "接收ZIP"),
        (230, 532, 100, 26, "解压配对"),
        (350, 532, 110, 26, "批次打包"),
        (480, 532, 130, 26, "批量前向传播"),
        (630, 532, 130, 26, "结果ZIP返回"),
    ]
    prev_right = None
    for x, y, bw, bh, lbl in batch_steps:
        lines.append(node_rect(x, y, bw, bh, lbl, "", fill="#f9fafb", stroke="#6b7280", shadow=False, rx=4))
        if prev_right is not None:
            lines.append(arrow_line(prev_right, y+bh/2, x, y+bh/2, "neutral", stroke_width=1.2))
        prev_right = x + bw

    lines += svg_end()
    save_svg("inference_pipeline", lines)



def gen_er_diagram():
    w, h = 1200, 820
    lines = svg_start(w, h)

    def entity(x, y, w, title, attrs, pk_idx=0):
        eh = 32 + len(attrs)*20
        out = []
        out.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{eh}" rx="2" fill="#ffffff" stroke="#374151" stroke-width="1.5"/>')
        out.append(f'  <line x1="{x}" y1="{y+26}" x2="{x+w}" y2="{y+26}" stroke="#374151" stroke-width="1.5"/>')
        out.append(f'  <text x="{x+w/2}" y="{y+18}" text-anchor="middle" font-size="13px" font-weight="700" fill="#111827">{title}</text>')
        for i, attr in enumerate(attrs):
            ay = y + 40 + i*18
            weight = "700" if i == pk_idx else "400"
            out.append(f'  <text x="{x+8}" y="{ay}" font-size="11px" font-weight="{weight}" fill="#1f2937">{attr}</text>')
        return "\n".join(out), eh

    # Row 1 (3 entities, spread across width)
    e1, h1 = entity(80, 60, 180, "user", ["id (PK)", "name", "email", "password_hash", "created_at"])
    lines.append(e1)
    e4, h4 = entity(420, 60, 220, "task", ["id (PK)", "user_id (FK)", "model_id (FK)", "name", "task_type", "total_count", "processed_count", "status", "created_at", "completed_at"])
    lines.append(e4)
    e7, h7 = entity(760, 60, 220, "model", ["id (PK)", "name", "description", "endpoint_url", "status", "batch_size", "created_at", "updated_at"])
    lines.append(e7)

    r2y = 60 + max(h1, h4, h7) + 55
    # Row 2 (2 entities, left and right)
    e2, h2 = entity(80, r2y, 180, "admin_user", ["id (PK)", "name", "email", "password_hash", "role", "created_at"])
    lines.append(e2)
    e5, h5 = entity(620, r2y, 220, "task_detail", ["id (PK)", "task_id (FK)", "name", "opt_image_url", "sar_image_url", "result_url", "result_heatmap_url", "status", "error_message", "created_at", "completed_at"])
    lines.append(e5)

    r3y = r2y + max(h2, h5) + 55
    # Row 3 (2 entities, left and right)
    e3, h3 = entity(80, r3y, 180, "api_key", ["id (PK)", "user_id (FK)", "key_value", "name", "status", "created_at"])
    lines.append(e3)
    e6, h6 = entity(620, r3y, 220, "task_detail_mark", ["id (PK)", "task_detail_id (FK)", "task_id (FK)", "marked_by (FK)", "remark", "created_at"])
    lines.append(e6)

    cy_user = 60 + h1/2
    cy_task = 60 + h4/2
    cy_model = 60 + h7/2
    cy_admin = r2y + h2/2
    cy_td = r2y + h5/2
    cy_api = r3y + h3/2
    cy_mark = r3y + h6/2
    bot_r1 = 60 + max(h1, h4, h7)
    bot_r2 = r2y + max(h2, h5)

    # Relationships
    # user -> task (row 1)
    lines.append(arrow_line(260, cy_user, 420, cy_task, "neutral", stroke_width=1.2))
    lines.append(f'  <text x="335" y="{cy_user-8}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">1</text>')
    lines.append(f'  <text x="410" y="{cy_task-8}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">*</text>')

    # model -> task (row 1)
    lines.append(arrow_line(760, cy_model, 640, cy_task, "neutral", stroke_width=1.2))
    lines.append(f'  <text x="700" y="{cy_model-8}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">1</text>')
    lines.append(f'  <text x="650" y="{cy_task-8}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">*</text>')

    # task -> task_detail (diagonal down-right)
    lines.append(arrow_line(530, bot_r1, 730, r2y, "neutral", stroke_width=1.2))
    lines.append(f'  <text x="620" y="{bot_r1+12}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">1</text>')
    lines.append(f'  <text x="720" y="{r2y-4}" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">*</text>')

    # task_detail -> task_detail_mark (vertical)
    lines.append(arrow_line(730, bot_r2, 730, r3y, "neutral", stroke_width=1.2))
    lines.append(f'  <text x="740" y="{bot_r2+12}" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">1</text>')
    lines.append(f'  <text x="740" y="{r3y-4}" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">*</text>')

    # user -> api_key (polyline around admin_user)
    lines.append(f'  <polyline points="260,{cy_user} 340,{cy_user} 340,{cy_api} 260,{cy_api}" fill="none" stroke="#6b7280" stroke-width="1.2" marker-end="url(#arrowhead-neutral)"/>')
    lines.append(f'  <text x="345" y="{cy_user-8}" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">1</text>')
    lines.append(f'  <text x="345" y="{cy_api-4}" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">*</text>')

    # admin_user -> task_detail_mark (diagonal across)
    lines.append(arrow_line(260, cy_admin, 620, cy_mark, "neutral", stroke_width=1.2))
    lines.append(f'  <text x="430" y="{cy_admin-8}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">1</text>')
    lines.append(f'  <text x="610" y="{cy_mark-8}" text-anchor="middle" font-size="12px" font-weight="600" fill="{TEXT_SECONDARY}">*</text>')

    lines += svg_end()
    save_svg("er_diagram", lines)


def gen_single_detection_flow():
    w, h = 960, 840
    lines = svg_start(w, h)

    def flow_rect(x, y, bw, bh, label, fill="#ffffff", stroke="#d1d5db"):
        return node_rect(x, y, bw, bh, label, "", fill=fill, stroke=stroke, shadow=False, rx=6)

    y_start = 50
    step_h = 36
    gap = 10
    y = y_start
    xs = []
    ys = []

    steps = [
        ("开始", "#fce7f3", "#ec4899"),
        ("用户上传灾前光学影像与灾后SAR影像", "#ffffff", "#d1d5db"),
        ("用户端校验文件格式与大小", "#ffffff", "#d1d5db"),
        ("选择检测模型并提交", "#ffffff", "#d1d5db"),
        ("POST 请求发送至业务层", "#ffffff", "#d1d5db"),
        ("业务层创建任务记录 (PENDING)", "#ffffff", "#d1d5db"),
        ("返回任务标识符 TaskId", "#ffffff", "#d1d5db"),
        ("用户端建立 WebSocket 连接", "#ffffff", "#d1d5db"),
        ("异步调度：TaskSimulator 读取任务", "#f0fdf4", "#22c55e"),
        ("HTTP 调用模型服务层", "#f0fdf4", "#22c55e"),
        ("模型加载权重 → 预处理 → 前向传播", "#f0fdf4", "#22c55e"),
        ("生成变化掩码与热力图并返回", "#f0fdf4", "#22c55e"),
        ("业务层保存结果并更新数据库", "#ffffff", "#d1d5db"),
        ("任务状态迁移为 COMPLETED", "#ffffff", "#d1d5db"),
        ("WebSocket 推送完成通知", "#ffffff", "#d1d5db"),
        ("用户端自动展示检测结果", "#ffffff", "#d1d5db"),
        ("结束", "#fce7f3", "#ec4899"),
    ]

    for lbl, fill, stroke in steps:
        bw = 320 if len(lbl) < 20 else 380
        x = (w - bw) / 2
        lines.append(flow_rect(x, y, bw, step_h, lbl, fill, stroke))
        xs.append(x + bw/2)
        ys.append(y)
        y += step_h + gap

    # Connect arrows
    for i in range(len(steps)-1):
        x1 = xs[i]
        y1 = ys[i] + step_h
        x2 = xs[i+1]
        y2 = ys[i+1]
        lines.append(arrow_line(x1, y1, x2, y2, "neutral", stroke_width=1.2))

    lines += svg_end()
    save_svg("single_detection_flow", lines)


def gen_batch_detection_flow():
    w, h = 960, 660
    lines = svg_start(w, h)

    steps = [
        (380, 50, 200, 36, "开始", "#fce7f3", "#ec4899"),
        (300, 100, 360, 36, "上传包含 A/ 与 B/ 子目录的 ZIP", "#ffffff", "#d1d5db"),
        (320, 150, 320, 36, "后端解压并校验目录结构", "#ffffff", "#d1d5db"),
        (320, 200, 320, 36, "按文件名一一配对影像", "#ffffff", "#d1d5db"),
        (320, 250, 320, 36, "为每对影像创建明细记录", "#ffffff", "#d1d5db"),
        (300, 300, 360, 36, "按 batch_size 分批打包为临时 ZIP", "#ffffff", "#d1d5db"),
        (300, 350, 360, 36, "发送至模型服务层批量推理", "#ffffff", "#d1d5db"),
        (320, 400, 320, 36, "模型一次性前向传播", "#fef3c7", "#f59e0b"),
        (320, 450, 320, 36, "返回结果 ZIP 并解压", "#ffffff", "#d1d5db"),
        (320, 500, 320, 36, "逐条更新明细状态与进度", "#ffffff", "#d1d5db"),
        (320, 550, 320, 36, "全部完成后更新主任务状态", "#ffffff", "#d1d5db"),
    ]

    for i, (x, y, bw, bh, lbl, fill, stroke) in enumerate(steps):
        lines.append(node_rect(x, y, bw, bh, lbl, "", fill=fill, stroke=stroke, shadow=False, rx=6))
        if i < len(steps) - 1:
            lines.append(arrow_line(x+bw/2, y+bh, x+bw/2, steps[i+1][1], "neutral", stroke_width=1.2))

    # Note
    lines.append(node_rect(720, 450, 210, 45, "单个失败不影响", "同批次其他明细", fill="#f9fafb", stroke="#6b7280", shadow=False, rx=4))
    lines.append(arrow_line(640, 472, 720, 472, "neutral", stroke_width=1.2, dash="4 2"))

    lines += svg_end()
    save_svg("batch_detection_flow", lines)


def gen_review_mark_flow():
    w, h = 960, 720
    lines = svg_start(w, h)

    y = 80
    steps = [
        (380, 80, 200, 40, "开始", "#fce7f3", "#ec4899"),
        (300, 140, 360, 40, "管理员进入任务详情页", "#ffffff", "#d1d5db"),
        (280, 200, 400, 50, "页面展示四图并列：光学 / SAR / 掩码 / 热力图", "#ffffff", "#d1d5db"),
        (300, 275, 360, 40, "逐条比对原始影像与检测结果", "#ffffff", "#d1d5db"),
        (340, 345, 120, 45, "是否存在\n明显错误？", "#fef3c7", "#f59e0b"),
        (560, 345, 160, 45, "无错误：跳过", "#f3f4f6", "#6b7280"),
        (340, 425, 120, 45, "点击标记开关", "#ffffff", "#d1d5db"),
        (300, 495, 200, 45, "调用标记接口", "#ffffff", "#d1d5db"),
        (300, 565, 200, 45, "持久化标记记录", "#ffffff", "#d1d5db"),
        (340, 640, 120, 40, "结束", "#fce7f3", "#ec4899"),
    ]
    for i, (x, y, bw, bh, lbl, fill, stroke) in enumerate(steps):
        if "是否存在" in lbl:
            lines.append(node_diamond(x+bw/2, y+bh/2, bw, bh, lbl, fill=fill, stroke=stroke))
        else:
            lines.append(node_rect(x, y, bw, bh, lbl, "", fill=fill, stroke=stroke, shadow=False, rx=6))

    # Arrows
    for i in range(len(steps)-1):
        if i == 3:
            lines.append(arrow_line(480, 250, 480, 275, "neutral", stroke_width=1.2))
        elif i == 4:
            # diamond down -> yes
            lines.append(arrow_line(400, 390, 400, 425, "neutral", stroke_width=1.2))
            lines.append(f'  <text x="408" y="412" font-size="11px" font-weight="600" fill="{TEXT_SECONDARY}">是</text>')
            # diamond right -> no
            lines.append(arrow_line(460, 367, 560, 367, "neutral", stroke_width=1.2))
            lines.append(f'  <text x="505" y="360" font-size="11px" font-weight="600" fill="{TEXT_SECONDARY}">否</text>')
            # no branch down and join
            lines.append(arrow_line(640, 390, 640, 660, "neutral", stroke_width=1.2))
            lines.append(arrow_line(640, 660, 460, 660, "neutral", stroke_width=1.2))
        else:
            prev = steps[i]
            curr = steps[i+1]
            px = prev[0] + prev[2]/2
            py = prev[1] + prev[3]
            cx = curr[0] + curr[2]/2
            cy = curr[1]
            if i == 8:
                px = 400; py = 470; cx = 400; cy = 495
            elif i == 9:
                px = 400; py = 540; cx = 400; cy = 565
            elif i == 10:
                px = 400; py = 610; cx = 400; cy = 640
            lines.append(arrow_line(px, py, cx, cy, "neutral", stroke_width=1.2))

    # Side notes
    lines.append(node_rect(80, 275, 190, 55, "支持批量标记", "任务列表页勾选后批量操作", fill="#f9fafb", stroke="#6b7280", shadow=False, rx=4))
    lines.append(arrow_line(270, 302, 280, 302, "neutral", stroke_width=1.2, dash="4 2"))

    lines.append(node_rect(80, 495, 190, 55, "标记管理页面", "检索、查看与打包导出", fill="#f9fafb", stroke="#6b7280", shadow=False, rx=4))
    lines.append(arrow_line(270, 522, 300, 522, "neutral", stroke_width=1.2, dash="4 2"))

    lines += svg_end()
    save_svg("review_mark_flow", lines)


def gen_deploy_topology():
    w, h = 960, 720
    lines = svg_start(w, h)

    # Internet
    lines.append(cloud_shape(380, 50, 200, 60, "Internet", fill="#dbeafe", stroke="#3b82f6"))

    # Nginx
    lines.append(node_rect(340, 140, 280, 60, "Nginx 反向代理网关", "SSL 终结 / 静态资源 / 路由分发", fill="#fef3c7", stroke="#f59e0b"))
    lines.append(arrow_line(480, 110, 480, 140, "neutral"))

    # Main server container
    lines.append(f'  <rect x="80" y="230" width="800" height="300" rx="6" fill="#f9fafb" stroke="#6b7280" stroke-width="2" stroke-dasharray="6 4"/>')

    # User frontend
    lines.append(node_rect(120, 280, 160, 60, "用户端", "Vue 3 静态资源", fill="#ffffff", stroke="#3b82f6"))
    lines.append(arrow_line(400, 200, 280, 280, "read"))

    # Admin frontend
    lines.append(node_rect(320, 280, 160, 60, "管理端", "Vue 3 静态资源", fill="#ffffff", stroke="#3b82f6"))
    lines.append(arrow_line(440, 200, 400, 280, "read"))

    # Business backend
    lines.append(node_rect(520, 280, 200, 60, "业务层", "Spring Boot WebFlux :8080", fill="#ffffff", stroke="#22c55e"))
    lines.append(arrow_line(520, 200, 560, 280, "read", label="API"))

    # MySQL
    lines.append(cylinder(560, 400, 160, 55, "MySQL", fill="#ffffff", stroke="#a855f7"))
    lines.append(arrow_line(620, 340, 640, 400, "control", label="JPA"))

    # Model service (separate)
    lines.append(node_rect(120, 400, 380, 70, "模型服务层", "Flask + PyTorch (GPU 服务器) :5000 / Gunicorn", fill="#ffffff", stroke="#eab308"))
    lines.append(arrow_line(520, 310, 500, 310, "data", stroke_width=1.5))
    lines.append(arrow_line(500, 310, 500, 400, "data", label="HTTP"))

    # Legend (right side)
    lines.append(legend(760, 580, [
        ("read", "静态资源 / REST API"),
        ("control", "JPA 数据访问"),
        ("data", "HTTP 模型调用"),
    ]))

    lines += svg_end()
    save_svg("deploy_topology", lines)


if __name__ == "__main__":
    gen_use_case()
    gen_system_architecture()
    gen_file_storage()
    gen_backend_components()
    gen_inference_pipeline()
    gen_er_diagram()
    gen_single_detection_flow()
    gen_batch_detection_flow()
    gen_review_mark_flow()
    gen_deploy_topology()
    print("All diagrams regenerated with fireworks-tech-graph skill.")
