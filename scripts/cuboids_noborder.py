import matplotlib.pyplot as plt
import numpy as np
import sys
import os

# 关闭 libpng 警告
import warnings
warnings.filterwarnings("ignore")

# 斜二测变换
def oblique2(x, y, z):
    x_ = x + y * np.cos(np.pi / 4) * 0.5
    y_ = z + y * np.sin(np.pi / 4) * 0.5
    return x_, y_

# 生成长方体8顶点
def generate_cuboid_vertices(origin_x, origin_y, origin_z, a, b, h):
    return [
        (origin_x, origin_y, origin_z),
        (origin_x+a, origin_y, origin_z),
        (origin_x+a, origin_y+b, origin_z),
        (origin_x, origin_y+b, origin_z),
        (origin_x, origin_y, origin_z+h),
        (origin_x+a, origin_y, origin_z+h),
        (origin_x+a, origin_y+b, origin_z+h),
        (origin_x, origin_y+b, origin_z+h)
    ]

def is_excluded(p1, p2, exclude_list):
    edge = sorted([p1, p2])
    for e in exclude_list:
        if edge == sorted(e):
            return True
    return False

def get_partial_range(p1, p2, partial_list):
    edge = sorted([p1, p2])
    for item in partial_list:
        if edge == sorted(item[0]):
            return item[1]
    return False

def draw_partial_edge(p1, p2, t_range, color='k', linewidth=1.5):
    (x1,y1,z1),(x2,y2,z2) = p1,p2
    t0,t1 = t_range
    xs = x1+(x2-x1)*t0
    ys = y1+(y2-y1)*t0
    zs = z1+(z2-z1)*t0
    xe = x1+(x2-x1)*t1
    ye = y1+(y2-y1)*t1
    ze = z1+(z2-z1)*t1
    px1,py1 = oblique2(xs,ys,zs)
    px2,py2 = oblique2(xe,ye,ze)
    plt.plot([px1,px2],[py1,py2], color=color, linewidth=linewidth)

def get_visible_edges(points, max_x, min_y, max_z, draw_right):
    edges = []
    n = len(points)
    for i in range(n):
        x1,y1,z1 = points[i]
        for j in range(i+1,n):
            x2,y2,z2 = points[j]
            diff = sum([x1!=x2,y1!=y2,z1!=z2])
            if diff!=1:
                continue
            front = (y1==min_y and y2==min_y)
            top  = (z1==max_z and z2==max_z)
            right= draw_right and (x1==max_x and x2==max_x)
            if front or top or right:
                edges.append([i,j])
    return edges

# 主绘图函数
def draw_three_cuboids(face_color):
    origin = (2, 0, 0)
    a, b, h = 2, 10, 10
    gaps = [1, 0]
    t_bottom = 0.27
    t_top = 0.9

    ox, oy, oz = origin
    all_cuboids = []
    cx = ox

    c1 = generate_cuboid_vertices(cx, oy, oz, a, b, h)
    all_cuboids.append(c1)
    cx += a + gaps[0]
    c2 = generate_cuboid_vertices(cx, oy, oz, a, b, h)
    all_cuboids.append(c2)
    cx += a + gaps[1]
    c3 = generate_cuboid_vertices(cx, oy, oz, a, b, h)
    all_cuboids.append(c3)

    exclude_edges = [
        [(c2[1][0], oy+b, oz+h), (c2[1][0], oy+b, oz)],
        [(c2[1][0], oy, oz),     (c2[1][0], oy+b, oz)]
    ]
    partial_edges = [
        [((c1[1][0], oy+b, oz+h), (c1[1][0], oy+b, oz)), (t_top, 1.0)],
        [((c1[1][0], oy, oz),     (c1[1][0], oy+b, oz)), (0.0, t_bottom)]
    ]

    all_proj_x = []
    all_proj_y = []
    for idx, cub in enumerate(all_cuboids):
        proj = [oblique2(x,y,z) for x,y,z in cub]
        px, py = zip(*proj)
        all_proj_x.extend(px)
        all_proj_y.extend(py)

        f = [proj[0], proj[1], proj[5], proj[4]]
        fx, fy = zip(*f)
        plt.fill(fx, fy, color=face_color, alpha=1.0)

        t = [proj[4], proj[5], proj[6], proj[7]]
        tx, ty = zip(*t)
        plt.fill(tx, ty, color=face_color, alpha=1.0)

        draw_right = (idx == 0 or idx == 2)
        if draw_right:
            r = [proj[1], proj[2], proj[6], proj[5]]
            rx, ry = zip(*r)
            plt.fill(rx, ry, color=face_color, alpha=1.0)

        max_x = cub[1][0]
        min_y = cub[0][1]
        max_z = cub[4][2]
        edges = get_visible_edges(cub, max_x, min_y, max_z, draw_right)

        for s, t_idx in edges:
            p1 = cub[s]
            p2 = cub[t_idx]
            if is_excluded(p1, p2, exclude_edges):
                continue
            pr = get_partial_range(p1, p2, partial_edges)
            if pr:
                draw_partial_edge(p1, p2, pr)
            else:
                plt.plot([px[s], px[t_idx]], [py[s], py[t_idx]], 'k', linewidth=1.5)

    # 左右边距最小，上下不动
    x_margin = 0.0
    y_margin = 0.2
    plt.xlim(min(all_proj_x)-x_margin, max(all_proj_x)+x_margin)
    plt.ylim(min(all_proj_y)-y_margin, max(all_proj_y)+y_margin)

# ===================== 命令行传参 + 颜色自动修复 =====================
if __name__ == "__main__":
    # 默认纯红色
    color = "#ff0000"

    if len(sys.argv) >= 2:
        color = sys.argv[1].strip()
        # 自动替换全角 # 为半角 #
        color = color.replace("＃", "#")
        # 自动补 # 号
        if len(color) == 6 and color.isalnum():
            color = "#" + color

    color_name = color.replace("#", "")

    plt.figure()
    draw_three_cuboids(color)

    plt.axis('equal')
    plt.axis('off')
    plt.grid(False)
    plt.tight_layout(pad=0)

    svg_name = f"cuboids_{color_name}.svg"
    plt.savefig(svg_name, format="svg", bbox_inches="tight", pad_inches=0, transparent=True)
    plt.close()

    print(f"✅ 已生成：{svg_name}")