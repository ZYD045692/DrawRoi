import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib.font_manager import FontProperties
import os

def lighten_color(color, amount=0.3):
    import matplotlib.colors as mcolors
    try:
        c = mcolors.to_rgb(color)
        return (min(1, c[0] + amount), min(1, c[1] + amount), min(1, c[2] + amount))
    except:
        return color

def darken_color(color, amount=0.3):
    import matplotlib.colors as mcolors
    try:
        c = mcolors.to_rgb(color)
        return (max(0, c[0] - amount), max(0, c[1] - amount), max(0, c[2] - amount))
    except:
        return color

def draw_3d_cube(ax, ox, oy, w, h, dx, dy, color, label="", label_color='white', fontsize=12):
    """
    斜二测投影 3D 立方体。
    ox, oy: 前面左下角坐标
    w: 正面宽度, h: 正面高度
    dx, dy: 深度投影分量
    """
    p0 = (ox, oy)              # 前面左下
    p1 = (ox + w, oy)          # 前面右下
    p2 = (ox + w, oy - h)      # 前面右上
    p3 = (ox, oy - h)          # 前面左上
    p4 = (ox + dx, oy - h - dy)      # 后面左上
    p5 = (ox + w + dx, oy - h - dy)  # 后面右上
    p6 = (ox + w + dx, oy - dy)      # 后面右下

    front = Polygon([p0, p1, p2, p3], closed=True, facecolor=color, edgecolor='black', linewidth=1)
    top   = Polygon([p3, p2, p5, p4], closed=True, facecolor=lighten_color(color, 0.25), edgecolor='black', linewidth=1)
    right = Polygon([p1, p2, p5, p6], closed=True, facecolor=darken_color(color, 0.2), edgecolor='black', linewidth=1)
    ax.add_patch(front)
    ax.add_patch(top)
    ax.add_patch(right)

    if label:
        ax.text(ox + w/2, oy - h/2, label, ha='center', va='center',
                fontsize=fontsize, fontweight='bold', color=label_color)

def draw_box(ax, x, y, w, h, text, color='#f3f3f3', fontsize=10):
    """带边框矩形框（Pooling / Sigmoid），(x,y)=top-left"""
    rect = Rectangle((x, y), w, h, linewidth=1.2, edgecolor='#333333', facecolor=color)
    ax.add_patch(rect)
    kwargs = {'ha': 'center', 'va': 'center', 'fontsize': fontsize, 'fontweight': 'bold'}
    if CN_FONT:
        kwargs['fontproperties'] = CN_FONT
    ax.text(x + w/2, y + h/2, text, **kwargs)

def draw_arrow(ax, x1, y1, x2, y2, color='black'):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                 arrowprops=dict(arrowstyle="->", color=color, lw=1.5))

def draw_cn_text(ax, x, y, text, fontsize=12, **kwargs):
    if CN_FONT:
        kwargs['fontproperties'] = CN_FONT
    ax.text(x, y, text, fontsize=fontsize, **kwargs)

# --- 中文字体 ---
CN_FONT = None
for _p in [r'C:\Windows\Fonts\simhei.ttf', r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simsun.ttc']:
    if os.path.exists(_p):
        CN_FONT = FontProperties(fname=_p)
        break

def draw_bgm_diagram():
    fig, ax = plt.subplots(figsize=(18, 10))
    ax.set_xlim(0, 18)
    ax.set_ylim(10, 0)
    ax.axis('off')

    # 颜色
    C_BLUE   = '#2b7bba'
    C_RED    = '#cc0000'
    C_BLUE_L = '#7fb8e0'
    C_RED_L  = '#e06666'
    C_PURPLE = '#8e44ad'

    # 3D 投影 (45° 斜二测)
    DX, DY = 0.5, 0.5

    # ========== 布局坐标 ==========
    # 方块通用尺寸
    FW, FH = 2.0, 1.5   # 输入特征块
    GW, GH = 0.8, 1.2   # 门控向量块
    PW, PH = 2.5, 1.2   # 池化框
    SW, SH = 1.2, 1.2   # Sigmoid 框
    FPW, FPH = 2.0, 1.5 # 输出特征块
    OW, OH = 2.5, 1.5   # 最终输出

    # 两条处理通道的中心 Y
    UY = 3.8   # upper lane center
    LY = 6.2   # lower lane center

    # === 4 个输入特征 (ox, oy = 左下) ===
    f1_top = (1.0, UY + FH/2)     # F1 上 (蓝), center=UY 上方
    f2_top = (1.0, UY + FH/2)     # F2 上 (红), 同F1位置但不同用途
    f1_bot = (1.0, LY + FH/2)     # F1 下 (蓝), center=LY 上方
    f2_bot = (1.0, LY + FH/2)     # F2 下 (红), 同F1位置

    # 实际上需要 4 个不同 Y 坐标的块——两两重叠不行。
    # 重新规划：从顶到底排 4 个块，中心等距
    # 可用 Y 范围 ~ 1.5 到 8.5，间距 ~ 2.33
    centers = [2.0, 4.0, 6.0, 8.0]  # F1_top, F2_top, F1_bot, F2_bot 中心
    f1_top = (1.0, centers[0] + FH/2)  # oy = 2.0 + 0.75 = 2.75
    f2_top = (1.0, centers[1] + FH/2)  # oy = 4.75
    f1_bot = (1.0, centers[2] + FH/2)  # oy = 6.75
    f2_bot = (1.0, centers[3] + FH/2)  # oy = 8.75

    # 处理框 (x, y = top-left):
    # 上通道: center = 4.0
    box_top  = (4.2, centers[1] - PH/2)  # 池化上, top=3.4
    sig_top  = (9.2, centers[1] - SH/2)  # Sigmoid 上, top=3.4
    # 下通道: center = 6.0
    box_bot  = (4.2, centers[2] - PH/2)  # 池化下, top=5.4
    sig_bot  = (9.2, centers[2] - SH/2)  # Sigmoid 下, top=5.4

    # 门控向量 (ox, oy = 左下):
    g2 = (7.5, centers[1] + GH/2)   # oy = 4.6
    g1 = (7.5, centers[2] + GH/2)   # oy = 6.6
    G2 = (11.0, centers[1] + GH/2)  # oy = 4.6
    G1 = (11.0, centers[2] + GH/2)  # oy = 6.6

    # 交叉门控乘法位置
    x_gate_top = 13.0
    y_gate_top = 3.0    # F1 (2.0) 与 G2 (4.0) 之间
    x_gate_bot = 13.0
    y_gate_bot = 7.0    # G1 (6.0) 与 F2 (8.0) 之间

    # 输出特征 (左下):
    f1p = (14.5, 3.25)  # F'1, center=2.5
    f2p = (14.5, 8.25)  # F'2, center=7.5

    # 融合
    x_add = 16.0
    y_add = 4.8
    x_out = 17.0
    y_out = 5.0       # Output, center≈4.25

    # ========== 绘制 ==========
    # --- 1. 输入特征 ---
    for args in [
        (*f1_top, FW, FH, DX, DY, C_BLUE,  "$F_1$"),
        (*f2_top, FW, FH, DX, DY, C_RED,   "$F_2$"),
        (*f1_bot, FW, FH, DX, DY, C_BLUE,  "$F_1$"),
        (*f2_bot, FW, FH, DX, DY, C_RED,   "$F_2$"),
    ]:
        draw_3d_cube(ax, *args)

    # --- 2. 上通道: F2(top) → Pool → g2 → Sigmoid → G2 ---
    draw_box(ax, *box_top, PW, PH, "全局平均池化\n(Global Avg Pooling)", fontsize=9)
    # F2(top) → Pool
    draw_arrow(ax, f2_top[0]+FW, f2_top[1]-FH/2,
               box_top[0], box_top[1]+PH/2)

    draw_3d_cube(ax, *g2, GW, GH, DX*0.6, DY*0.6, C_RED_L, "$g_2$", 'black', 9)
    draw_arrow(ax, box_top[0]+PW, box_top[1]+PH/2, g2[0], g2[1]-GH/2)

    draw_box(ax, *sig_top, SW, SH, "Sigmoid\n($\\sigma$)", fontsize=9)
    draw_arrow(ax, g2[0]+GW, g2[1]-GH/2, sig_top[0], sig_top[1]+SH/2)

    draw_3d_cube(ax, *G2, GW, GH, DX*0.6, DY*0.6, C_RED_L, "$G_2$", 'black', 9)
    draw_arrow(ax, sig_top[0]+SW, sig_top[1]+SH/2, G2[0], G2[1]-GH/2)

    # --- 3. 下通道: F1(bot) → Pool → g1 → Sigmoid → G1 ---
    draw_box(ax, *box_bot, PW, PH, "全局平均池化\n(Global Avg Pooling)", fontsize=9)
    draw_arrow(ax, f1_bot[0]+FW, f1_bot[1]-FH/2,
               box_bot[0], box_bot[1]+PH/2)

    draw_3d_cube(ax, *g1, GW, GH, DX*0.6, DY*0.6, C_BLUE_L, "$g_1$", 'black', 9)
    draw_arrow(ax, box_bot[0]+PW, box_bot[1]+PH/2, g1[0], g1[1]-GH/2)

    draw_box(ax, *sig_bot, SW, SH, "Sigmoid\n($\\sigma$)", fontsize=9)
    draw_arrow(ax, g1[0]+GW, g1[1]-GH/2, sig_bot[0], sig_bot[1]+SH/2)

    draw_3d_cube(ax, *G1, GW, GH, DX*0.6, DY*0.6, C_BLUE_L, "$G_1$", 'black', 9)
    draw_arrow(ax, sig_bot[0]+SW, sig_bot[1]+SH/2, G1[0], G1[1]-GH/2)

    # --- 4. 交叉门控 ---
    # 上: G2 × F1(top) → F'1
    # 从 G2 到乘法
    draw_arrow(ax, G2[0]+GW, G2[1]-GH/2, x_gate_top, y_gate_top+0.1)
    # F1(top) 折线到乘法
    ax.plot([f1_top[0]+FW, 11.8, 11.8, x_gate_top],
            [f1_top[1]-FH/2, f1_top[1]-FH/2, y_gate_top+0.1, y_gate_top+0.1],
            color='black', lw=1.5)
    ax.text(12.7, 3.7, "⊗", fontsize=22, fontweight='bold')

    draw_3d_cube(ax, *f1p, FPW, FPH, DX, DY, C_BLUE_L, "$F'_1$", 'black', 11)
    draw_arrow(ax, x_gate_top+0.3, y_gate_top+0.1, f1p[0], f1p[1]-FPH/2)

    # 下: G1 × F2(bot) → F'2
    draw_arrow(ax, G1[0]+GW, G1[1]-GH/2, x_gate_bot, y_gate_bot-0.1)
    ax.plot([f2_bot[0]+FW, 11.8, 11.8, x_gate_bot],
            [f2_bot[1]-FH/2, f2_bot[1]-FH/2, y_gate_bot-0.1, y_gate_bot-0.1],
            color='black', lw=1.5)
    ax.text(12.7, 6.3, "⊗", fontsize=22, fontweight='bold')

    draw_3d_cube(ax, *f2p, FPW, FPH, DX, DY, C_RED_L, "$F'_2$", 'black', 11)
    draw_arrow(ax, x_gate_bot+0.3, y_gate_bot-0.1, f2p[0], f2p[1]-FPH/2)

    # --- 5. 特征融合 ---
    ax.text(x_add, y_add, "+", fontsize=32, fontweight='bold', ha='center', va='center')
    draw_arrow(ax, f1p[0]+FPW, f1p[1]-FPH/2, x_add-0.3, y_add)
    draw_arrow(ax, f2p[0]+FPW, f2p[1]-FPH/2, x_add-0.3, y_add)
    draw_3d_cube(ax, x_out, y_out, OW, OH, DX, DY, C_PURPLE, "$Output$", 'white', 12)
    draw_arrow(ax, x_add+0.3, y_add, x_out, y_out-OH/2)

    # --- 6. 公式标注 ---
    for args in [
        (g2[0], g2[1]-GH/2-0.6, "$g_2 = \\frac{1}{HW}\\sum_i\\sum_j F_2(i,j)$"),
        (G2[0], G2[1]-GH/2-0.6, "$G_2 = \\sigma(g_2) \\in (0,1)^{B\\times C}$"),
        (g1[0], g1[1]-GH/2-0.6, "$g_1 = \\frac{1}{HW}\\sum_i\\sum_j F_1(i,j)$"),
        (G1[0], G1[1]-GH/2-0.6, "$G_1 = \\sigma(g_1) \\in (0,1)^{B\\times C}$"),
    ]:
        ax.text(args[0], args[1], args[2], fontsize=11, ha='left')

    # 图例
    draw_cn_text(ax, 17.5, 1.5, "B = 批次大小\nC = 通道数\nH = 高度\nW = 宽度",
                 fontsize=11, color='#333', va='top',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#f9f9f9', edgecolor='#ccc'))

    draw_cn_text(ax, 9, -0.3, "BGM 模块结构示意图 (双向门控调制)",
                 fontsize=24, fontweight='bold', ha='center')

    # ========== 保存 ==========
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pictures')
    os.makedirs(out_dir, exist_ok=True)

    plt.tight_layout()
    fig.savefig(os.path.join(out_dir, 'BGM_architecture.svg'), format='svg', dpi=150, bbox_inches='tight')
    fig.savefig(os.path.join(out_dir, 'BGM_architecture.png'), format='png', dpi=200, bbox_inches='tight')
    print("Saved SVG + PNG")
    plt.show()

if __name__ == "__main__":
    draw_bgm_diagram()
