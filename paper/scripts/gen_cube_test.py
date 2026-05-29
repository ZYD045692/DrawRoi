import matplotlib.pyplot as plt
import numpy as np

# 长方体真实尺寸：长a，宽b，高h
a, b, h = 2, 10, 10

# 斜二测变换矩阵：y压缩1/2，45°投影
def oblique2(x, y, z):
    x_ = x + y * np.cos(np.pi / 4) * 0.5
    y_ = z + y * np.sin(np.pi / 4) * 0.5
    return x_, y_

# 8个顶点坐标
points = [
    (0, 0, 0), (a, 0, 0), (a, b, 0), (0, b, 0),
    (0, 0, h), (a, 0, h), (a, b, h), (0, b, h)
]

# 斜二测投影
proj = [oblique2(x, y, z) for x, y, z in points]
px, py = zip(*proj)

# ======================
# edges 全自动计算生成
# 完全不硬编码 [0,1] [1,2] 这类数字
# ======================
edges = []

# 下底面：0-1-2-3-0
for i in range(4):
    edges.append([i, (i+1) % 4])

# 上底面：4-5-6-7-4
for i in range(4):
    edges.append([4 + i, 4 + (i+1) % 4])

# 竖棱：0-4，1-5，2-6，3-7
for i in range(4):
    edges.append([i, i + 4])

# 绘图
plt.figure(figsize=(6,5))
for s,t in edges:
    plt.plot([px[s], px[t]], [py[s], py[t]], color='k', linewidth=1.5)

plt.axis('equal')
plt.title("长方体 斜二测画法")
plt.grid(False)
plt.show()
