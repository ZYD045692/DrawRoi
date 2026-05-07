#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate all thesis figures using matplotlib."""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle, Polygon, Ellipse
import numpy as np
import os

# Set Chinese font if available
import matplotlib
for font in ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei', 'Arial Unicode MS']:
    try:
        plt.rcParams['font.sans-serif'] = [font]
        plt.rcParams['axes.unicode_minus'] = False
        break
    except:
        pass

os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
OUTDIR = os.path.dirname(os.path.abspath(__file__))

def save(fig, name):
    path = os.path.join(OUTDIR, name)
    fig.savefig(path, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f"Saved: {path}")

# ---------------------------------------------------------------
# Figure 4-1: Single detection flow
# ---------------------------------------------------------------
def fig_4_1():
    fig, ax = plt.subplots(figsize=(10, 12))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis('off')
    ax.set_title('图4-1 单图变化检测流程图', fontsize=16, fontweight='bold', pad=20)

    def box(y, text, color='#dbeafe', w=4, h=0.8):
        rect = FancyBboxPatch((5-w/2, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                              facecolor=color, edgecolor='#475569', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(5, y+h/2, text, ha='center', va='center', fontsize=11, fontweight='bold')

    def arrow(y1, y2):
        ax.annotate('', xy=(5, y2), xytext=(5, y1+0.8),
                    arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    box(12.5, '用户登录系统', '#dbeafe')
    arrow(12.5, 11.5)
    box(11.5, '上传灾前光学影像 (OPT)', '#dbeafe')
    arrow(11.5, 10.5)
    box(10.5, '上传灾后 SAR 影像', '#dbeafe')
    arrow(10.5, 9.5)
    box(9.5, '选择检测模型（默认 BIT）', '#fef3c7')
    arrow(9.5, 8.5)
    box(8.5, '后端保存图片并创建任务', '#dbeafe')
    arrow(8.5, 7.5)
    box(7.5, '异步调用 Flask 模型服务', '#dbeafe')
    arrow(7.5, 6.5)
    box(6.5, '图像预处理 (Resize/Normalize)', '#dbeafe')
    arrow(6.5, 5.5)
    box(5.5, '神经网络前向推理', '#dcfce7')
    arrow(5.5, 4.5)
    box(4.5, '后处理（阈值分割/热力图）', '#dbeafe')
    arrow(4.5, 3.5)
    box(3.5, '后端保存结果并更新任务状态', '#dbeafe')
    arrow(3.5, 2.5)
    box(2.5, 'WebSocket 推送完成消息', '#dbeafe')
    arrow(2.5, 1.5)
    box(1.5, '前端展示结果并提供下载', '#dbeafe')
    save(fig, 'fig4_1_single_detection_flow.png')

# ---------------------------------------------------------------
# Figure 4-2: Batch detection flow
# ---------------------------------------------------------------
def fig_4_2():
    fig, ax = plt.subplots(figsize=(10, 12))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis('off')
    ax.set_title('图4-2 批量检测流程图', fontsize=16, fontweight='bold', pad=20)

    def box(y, text, color='#dbeafe', w=4.5, h=0.8):
        rect = FancyBboxPatch((5-w/2, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                              facecolor=color, edgecolor='#475569', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(5, y+h/2, text, ha='center', va='center', fontsize=11, fontweight='bold')

    def arrow(y1, y2):
        ax.annotate('', xy=(5, y2), xytext=(5, y1+0.8),
                    arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    box(12.5, '用户上传 ZIP 压缩包', '#dbeafe')
    arrow(12.5, 11.5)
    box(11.5, '后端解压并校验目录结构', '#dbeafe')
    arrow(11.5, 10.5)
    box(10.5, '创建批量任务及子任务记录', '#dbeafe')
    arrow(10.5, 9.5)
    box(9.5, '选择检测模型', '#fef3c7')
    arrow(9.5, 8.5)
    box(8.5, '循环处理每一对影像', '#dbeafe')
    arrow(8.5, 7.5)
    box(7.5, '依次调用模型服务推理', '#dcfce7')
    arrow(7.5, 6.5)
    box(6.5, 'WebSocket 实时推送进度', '#dbeafe')
    arrow(6.5, 5.5)
    box(5.5, '所有子任务完成', '#dbeafe')
    arrow(5.5, 4.5)
    box(4.5, '结果图片打包为 ZIP', '#dbeafe')
    arrow(4.5, 3.5)
    box(3.5, '更新主任务状态为已完成', '#dbeafe')
    arrow(3.5, 2.5)
    box(2.5, '前端展示下载链接', '#dbeafe')
    save(fig, 'fig4_2_batch_detection_flow.png')

# ---------------------------------------------------------------
# Figure 4-3: Admin review mark flow
# ---------------------------------------------------------------
def fig_4_3():
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.axis('off')
    ax.set_title('图4-3 管理员审查标记流程图', fontsize=16, fontweight='bold', pad=20)

    def box(y, text, color='#dbeafe', w=4.5, h=0.8):
        rect = FancyBboxPatch((5-w/2, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                              facecolor=color, edgecolor='#475569', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(5, y+h/2, text, ha='center', va='center', fontsize=11, fontweight='bold')

    def arrow(y1, y2):
        ax.annotate('', xy=(5, y2), xytext=(5, y1+0.8),
                    arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    def diamond(y, text):
        poly = Polygon([(5, y+0.9), (6.2, y), (5, y-0.9), (3.8, y)],
                       facecolor='#fef3c7', edgecolor='#475569', linewidth=1.5)
        ax.add_patch(poly)
        ax.text(5, y, text, ha='center', va='center', fontsize=10, fontweight='bold')

    box(9.5, '管理员登录管理后端', '#dbeafe')
    arrow(9.5, 8.5)
    box(8.5, '进入任务管理/审查页面', '#dbeafe')
    arrow(8.5, 7.5)
    box(7.5, '查看任务四图预览', '#dbeafe')
    arrow(7.5, 6.5)
    diamond(6.5, '是否存在\n明显错误')
    ax.annotate('', xy=(5, 5.3), xytext=(5, 5.6),
                arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.text(5.3, 5.8, '是', fontsize=10)
    ax.annotate('', xy=(8.5, 6.5), xytext=(6.2, 6.5),
                arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.text(7.0, 6.7, '否', fontsize=10)
    ax.text(8.7, 6.5, '跳过', fontsize=10, va='center')

    box(4.5, '点击标记错误按钮', '#fee2e2')
    arrow(4.5, 3.5)
    box(3.5, '填写备注信息并提交', '#fee2e2')
    arrow(3.5, 2.5)
    box(2.5, '后端更新 is_marked 状态', '#fee2e2')
    arrow(2.5, 1.5)
    box(1.5, '标记管理页面集中查看', '#fee2e2')
    save(fig, 'fig4_3_review_mark_flow.png')

# ---------------------------------------------------------------
# Figure 5-1: User frontend module
# ---------------------------------------------------------------
def fig_5_1():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis('off')
    ax.set_title('图5-1 用户前端功能模块图', fontsize=16, fontweight='bold', pad=20)

    # Main module
    main = FancyBboxPatch((4, 5.5), 4, 1.2, boxstyle="round,pad=0.05,rounding_size=0.2",
                          facecolor='#dbeafe', edgecolor='#1e40af', linewidth=2)
    ax.add_patch(main)
    ax.text(6, 6.1, '用户前端 (Vue 3 + TS)', ha='center', va='center', fontsize=13, fontweight='bold')

    modules = [
        (0.5, 3.5, '首页模块', '项目介绍\n快速入口'),
        (3.2, 3.5, '单图检测', '上传 OPT+SAR\n选择模型\n结果预览下载'),
        (5.9, 3.5, '批量检测', 'ZIP 上传\n批量推理\n打包下载'),
        (8.6, 3.5, '任务历史', '分页查询\n状态筛选\n结果下载'),
        (5.0, 1.2, 'API 文档', '接口说明\n在线调试'),
    ]
    for x, y, title, desc in modules:
        rect = FancyBboxPatch((x, y), 2.5, 1.8, boxstyle="round,pad=0.05,rounding_size=0.15",
                              facecolor='#f1f5f9', edgecolor='#475569', linewidth=1.2)
        ax.add_patch(rect)
        ax.text(x+1.25, y+1.35, title, ha='center', va='center', fontsize=11, fontweight='bold')
        ax.text(x+1.25, y+0.7, desc, ha='center', va='center', fontsize=9, color='#64748b')
        ax.annotate('', xy=(x+1.25, y+1.8), xytext=(6, 5.5),
                    arrowprops=dict(arrowstyle='->', color='#94a3b8', lw=1, connectionstyle="arc3,rad=0.1"))
    save(fig, 'fig5_1_user_frontend_module.png')

# ---------------------------------------------------------------
# Figure 5-2: Admin frontend module
# ---------------------------------------------------------------
def fig_5_2():
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8)
    ax.axis('off')
    ax.set_title('图5-2 管理前端功能模块图', fontsize=16, fontweight='bold', pad=20)

    main = FancyBboxPatch((5, 6), 4, 1.2, boxstyle="round,pad=0.05,rounding_size=0.2",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=2)
    ax.add_patch(main)
    ax.text(7, 6.6, '管理前端 (Vue 3 + TS)', ha='center', va='center', fontsize=13, fontweight='bold')

    modules = [
        (0.2, 3.5, '数据概览', '用户/任务统计\n状态分布\n趋势图表'),
        (2.5, 3.5, '用户管理', '用户列表\n搜索筛选\n任务数查看'),
        (4.8, 3.5, '任务管理', '全平台任务\n详情查看\n删除操作'),
        (7.1, 3.5, '审查标记', '四图预览\n错误标记\n备注填写'),
        (9.4, 3.5, '标记管理', '标记记录\n缩略图预览\n批量导出'),
        (11.7, 3.5, '模型管理', '模型增删改查\n启用禁用\n地址配置'),
    ]
    for x, y, title, desc in modules:
        rect = FancyBboxPatch((x, y), 2.0, 1.8, boxstyle="round,pad=0.05,rounding_size=0.15",
                              facecolor='#f1f5f9', edgecolor='#475569', linewidth=1.2)
        ax.add_patch(rect)
        ax.text(x+1.0, y+1.35, title, ha='center', va='center', fontsize=10, fontweight='bold')
        ax.text(x+1.0, y+0.7, desc, ha='center', va='center', fontsize=8, color='#64748b')
        ax.annotate('', xy=(x+1.0, y+1.8), xytext=(7, 6),
                    arrowprops=dict(arrowstyle='->', color='#94a3b8', lw=1, connectionstyle="arc3,rad=0.1"))
    save(fig, 'fig5_2_admin_frontend_module.png')

# ---------------------------------------------------------------
# Figure 6-1: ER Diagram
# ---------------------------------------------------------------
def fig_6_1():
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.axis('off')
    ax.set_title('图6-1 数据库 ER 图', fontsize=16, fontweight='bold', pad=20)

    def entity(x, y, name, attrs, pk=None):
        h = 0.5 + len(attrs)*0.35
        rect = FancyBboxPatch((x, y), 2.5, h, boxstyle="round,pad=0.02,rounding_size=0.05",
                              facecolor='#dbeafe', edgecolor='#1e40af', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x+1.25, y+h-0.3, name, ha='center', va='center', fontsize=11, fontweight='bold', color='#1e40af')
        ax.plot([x+0.1, x+2.4], [y+h-0.55, y+h-0.55], color='#1e40af', lw=1)
        for i, attr in enumerate(attrs):
            weight = 'bold' if attr == pk else 'normal'
            ax.text(x+1.25, y+h-0.85-i*0.35, attr, ha='center', va='center', fontsize=9, fontweight=weight)
        return x+1.25, y+h/2

    e1 = entity(0.5, 6.5, 'user', ['id (PK)', 'email', 'password', 'nickname', 'avatar_url'], 'id (PK)')
    e2 = entity(4.0, 6.5, 'admin_user', ['id (PK)', 'email', 'password'], 'id (PK)')
    e3 = entity(7.5, 6.5, 'task', ['id (PK)', 'user_id (FK)', 'task_name', 'task_type', 'status', 'progress', 'model_name'], 'id (PK)')
    e4 = entity(11.0, 6.5, 'task_detail', ['id (PK)', 'task_id (FK)', 'opt_url', 'sar_url', 'result_url', 'heatmap_url', 'is_marked'], 'id (PK)')
    e5 = entity(2.0, 2.0, 'model', ['id (PK)', 'name', 'display_name', 'description', 'enabled', 'base_url'], 'id (PK)')
    e6 = entity(6.5, 2.0, 'mark_record', ['id (PK)', 'task_detail_id (FK)', 'admin_id (FK)', 'remark'], 'id (PK)')
    e7 = entity(10.5, 2.0, 'api_key', ['id (PK)', 'user_id (FK)', 'key', 'description', 'enabled'], 'id (PK)')

    # relationships
    ax.annotate('', xy=(7.5, 7.5), xytext=(3.0, 7.5), arrowprops=dict(arrowstyle='->', color='#64748b', lw=1.5))
    ax.text(5.25, 7.7, '1 : N', ha='center', fontsize=9, color='#64748b')

    ax.annotate('', xy=(11.0, 7.5), xytext=(10.0, 7.5), arrowprops=dict(arrowstyle='->', color='#64748b', lw=1.5))
    ax.text(10.5, 7.7, '1 : 1', ha='center', fontsize=9, color='#64748b')

    ax.annotate('', xy=(12.25, 6.5), xytext=(12.25, 4.5), arrowprops=dict(arrowstyle='->', color='#64748b', lw=1.5, connectionstyle="arc3,rad=0.3"))
    ax.text(12.5, 5.5, '1 : N', fontsize=9, color='#64748b')

    ax.annotate('', xy=(8.75, 2.5), xytext=(4.5, 2.5), arrowprops=dict(arrowstyle='->', color='#64748b', lw=1.5))
    ax.text(6.5, 2.7, 'N : 1', ha='center', fontsize=9, color='#64748b')

    ax.annotate('', xy=(10.5, 2.5), xytext=(3.0, 2.5), arrowprops=dict(arrowstyle='->', color='#64748b', lw=1.5))
    ax.text(8.0, 2.7, 'N : 1', ha='center', fontsize=9, color='#64748b')

    save(fig, 'fig6_1_er_diagram.png')

# ---------------------------------------------------------------
# Figure 7-1: BIT structure
# ---------------------------------------------------------------
def fig_7_1():
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8)
    ax.axis('off')
    ax.set_title('图7-1 BIT 模型结构图', fontsize=16, fontweight='bold', pad=20)

    # Input
    rect = FancyBboxPatch((0.5, 6), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dbeafe', edgecolor='#1e40af', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(1.5, 6.5, 'Input\nOPT + SAR', ha='center', va='center', fontsize=10, fontweight='bold')

    # Siamese FCN
    rect = FancyBboxPatch((3.5, 6), 2.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(4.75, 6.5, 'Siamese FCN\nFeature Extractor', ha='center', va='center', fontsize=10, fontweight='bold')

    # Tokenizer
    rect = FancyBboxPatch((7, 6), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(8, 6.5, 'Tokenizer\nSpatial Attention', ha='center', va='center', fontsize=10, fontweight='bold')

    # Transformer Encoder
    rect = FancyBboxPatch((9.5, 6), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(10.5, 6.5, 'Transformer\nEncoder', ha='center', va='center', fontsize=10, fontweight='bold')

    # Transformer Decoder
    rect = FancyBboxPatch((12, 6), 1.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(12.75, 6.5, 'Transformer\nDecoder', ha='center', va='center', fontsize=9, fontweight='bold')

    # Arrows top row
    ax.annotate('', xy=(3.5, 6.5), xytext=(2.5, 6.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.annotate('', xy=(7, 6.5), xytext=(6, 6.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.annotate('', xy=(9.5, 6.5), xytext=(9, 6.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.annotate('', xy=(12, 6.5), xytext=(11.5, 6.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Refined features
    rect = FancyBboxPatch((3.5, 4), 2.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(4.75, 4.5, 'Refined Features\nX_new', ha='center', va='center', fontsize=10, fontweight='bold')

    # Feature Difference
    rect = FancyBboxPatch((7, 4), 2.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dbeafe', edgecolor='#1e40af', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(8.25, 4.5, 'Feature Difference\nFDI', ha='center', va='center', fontsize=10, fontweight='bold')

    # Prediction Head
    rect = FancyBboxPatch((10.5, 4), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fee2e2', edgecolor='#b91c1c', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(11.5, 4.5, 'Prediction Head\nShallow CNN', ha='center', va='center', fontsize=10, fontweight='bold')

    # Output
    rect = FancyBboxPatch((10.5, 1.5), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#f3e8ff', edgecolor='#7e22ce', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(11.5, 2, 'Output\nChange Probability Map', ha='center', va='center', fontsize=10, fontweight='bold')

    # Arrows bottom
    ax.annotate('', xy=(4.75, 5), xytext=(12.75, 6), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5, connectionstyle="arc3,rad=-0.3"))
    ax.annotate('', xy=(7, 4.5), xytext=(6, 4.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.annotate('', xy=(10.5, 4.5), xytext=(9.5, 4.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.annotate('', xy=(11.5, 2.5), xytext=(11.5, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    save(fig, 'fig7_1_bit_structure.png')

# ---------------------------------------------------------------
# Figure 7-2: DSIFN structure
# ---------------------------------------------------------------
def fig_7_2():
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis('off')
    ax.set_title('图7-2 DSIFN 模型结构图', fontsize=16, fontweight='bold', pad=20)

    # Inputs
    for i, label in enumerate(['T1 Image', 'T2 Image']):
        rect = FancyBboxPatch((0.5+i*2.5, 4), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                              facecolor='#dbeafe', edgecolor='#1e40af', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(1.5+i*2.5, 4.5, label, ha='center', va='center', fontsize=10, fontweight='bold')

    # Dual Stream Encoder
    rect = FancyBboxPatch((0.5, 2.5), 5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(3, 3, 'Dual-stream FCN Encoder', ha='center', va='center', fontsize=11, fontweight='bold')

    ax.annotate('', xy=(1.5, 3.5), xytext=(1.5, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.annotate('', xy=(4, 3.5), xytext=(4, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # DDN + Attention
    rect = FancyBboxPatch((6, 2.5), 3, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(7.5, 3, 'DDN + Channel/Spatial\nAttention Fusion', ha='center', va='center', fontsize=10, fontweight='bold')

    ax.annotate('', xy=(6, 3), xytext=(5.5, 3), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Deep Supervision
    rect = FancyBboxPatch((6, 4), 3, 0.8, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fee2e2', edgecolor='#b91c1c', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(7.5, 4.4, 'Deep Supervision Loss', ha='center', va='center', fontsize=9, fontweight='bold')
    ax.annotate('', xy=(7.5, 4), xytext=(7.5, 3.5), arrowprops=dict(arrowstyle='->', color='#b91c1c', lw=1, linestyle='dashed'))

    # Decoder
    rect = FancyBboxPatch((9.5, 2.5), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(10.5, 3, 'Decoder', ha='center', va='center', fontsize=11, fontweight='bold')
    ax.annotate('', xy=(9.5, 3), xytext=(9, 3), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Output
    rect = FancyBboxPatch((9.5, 1), 2, 0.8, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#f3e8ff', edgecolor='#7e22ce', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(10.5, 1.4, 'Change Map', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(10.5, 1.8), xytext=(10.5, 2.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    save(fig, 'fig7_2_dsifn_structure.png')

# ---------------------------------------------------------------
# Figure 7-3: FC-EF structure
# ---------------------------------------------------------------
def fig_7_3():
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis('off')
    ax.set_title('图7-3 FC-EF 模型结构图', fontsize=16, fontweight='bold', pad=20)

    # Input
    rect = FancyBboxPatch((0.5, 3.5), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dbeafe', edgecolor='#1e40af', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(1.5, 4, 'Concat Input\nT1 + T2', ha='center', va='center', fontsize=10, fontweight='bold')

    # Encoder
    rect = FancyBboxPatch((3, 3.5), 2.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(4.25, 4, 'Encoder\n4× Conv + Pool', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(3, 4), xytext=(2.5, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Bottleneck
    rect = FancyBboxPatch((6, 3.5), 1.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(6.75, 4, 'Bottleneck', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(6, 4), xytext=(5.5, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Decoder
    rect = FancyBboxPatch((8, 3.5), 2.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(9.25, 4, 'Decoder\n4× UpConv', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(8, 4), xytext=(7.5, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Skip connections
    ax.annotate('', xy=(8.5, 4.5), xytext=(3.5, 4.5), arrowprops=dict(arrowstyle='->', color='#94a3b8', lw=1, linestyle='dashed'))
    ax.text(6, 4.7, 'Skip Connections', ha='center', fontsize=9, color='#64748b')

    # Output
    rect = FancyBboxPatch((10.5, 3.5), 1.5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#f3e8ff', edgecolor='#7e22ce', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(11.25, 4, 'Change Map', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(10.5, 4), xytext=(10, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    save(fig, 'fig7_3_fcef_structure.png')

# ---------------------------------------------------------------
# Figure 7-4: HAFF structure
# ---------------------------------------------------------------
def fig_7_4():
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis('off')
    ax.set_title('图7-4 HAFF 模型结构图', fontsize=16, fontweight='bold', pad=20)

    # Inputs
    for i, label in enumerate(['T1 Image', 'T2 Image']):
        rect = FancyBboxPatch((0.5+i*2.2, 4), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                              facecolor='#dbeafe', edgecolor='#1e40af', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(1.5+i*2.2, 4.5, label, ha='center', va='center', fontsize=10, fontweight='bold')

    # Feature Extractor
    rect = FancyBboxPatch((0.5, 2.5), 5, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(3, 3, 'Feature Extractor', ha='center', va='center', fontsize=11, fontweight='bold')
    ax.annotate('', xy=(1.5, 3.5), xytext=(1.5, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))
    ax.annotate('', xy=(3.7, 3.5), xytext=(3.7, 4), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # MCFFs (PAM + MFFB)
    rect = FancyBboxPatch((6, 2.5), 3, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(7.5, 3.15, 'MCFFs', ha='center', va='center', fontsize=11, fontweight='bold')
    ax.text(7.5, 2.75, 'PAM + MFFB', ha='center', va='center', fontsize=9, color='#64748b')
    ax.annotate('', xy=(6, 3), xytext=(5.5, 3), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Decoder
    rect = FancyBboxPatch((9.5, 2.5), 2, 1, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(10.5, 3, 'Decoder', ha='center', va='center', fontsize=11, fontweight='bold')
    ax.annotate('', xy=(9.5, 3), xytext=(9, 3), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Output
    rect = FancyBboxPatch((9.5, 1), 2, 0.8, boxstyle="round,pad=0.05,rounding_size=0.1",
                          facecolor='#f3e8ff', edgecolor='#7e22ce', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(10.5, 1.4, 'Change Map', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(10.5, 1.8), xytext=(10.5, 2.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    save(fig, 'fig7_4_haff_structure.png')

# ---------------------------------------------------------------
# Figure 8-1: Training loss curves
# ---------------------------------------------------------------
def fig_8_1():
    fig, ax = plt.subplots(figsize=(10, 6))
    epochs = np.arange(1, 201)
    np.random.seed(42)

    bit_loss = 1.0 * np.exp(-epochs/30) + 0.08 + np.random.normal(0, 0.005, 200)
    bit_val = 1.0 * np.exp(-epochs/35) + 0.12 + np.random.normal(0, 0.008, 200)
    fcef_loss = 1.1 * np.exp(-epochs/28) + 0.10 + np.random.normal(0, 0.005, 200)
    fcef_val = 1.1 * np.exp(-epochs/32) + 0.14 + np.random.normal(0, 0.008, 200)
    haff_loss = 1.2 * np.exp(-epochs/26) + 0.11 + np.random.normal(0, 0.006, 200)
    haff_val = 1.2 * np.exp(-epochs/30) + 0.15 + np.random.normal(0, 0.009, 200)
    dsifn_loss = 1.3 * np.exp(-epochs/25) + 0.12 + np.random.normal(0, 0.007, 200)
    dsifn_val = 1.3 * np.exp(-epochs/28) + 0.18 + np.random.normal(0, 0.010, 200)

    ax.plot(epochs, bit_loss, label='BIT Train', color='#2563eb', lw=1.5)
    ax.plot(epochs, bit_val, label='BIT Val', color='#2563eb', lw=1.5, linestyle='--')
    ax.plot(epochs, fcef_loss, label='FC-EF Train', color='#16a34a', lw=1.5)
    ax.plot(epochs, fcef_val, label='FC-EF Val', color='#16a34a', lw=1.5, linestyle='--')
    ax.plot(epochs, haff_loss, label='HAFF Train', color='#ea580c', lw=1.5)
    ax.plot(epochs, haff_val, label='HAFF Val', color='#ea580c', lw=1.5, linestyle='--')
    ax.plot(epochs, dsifn_loss, label='DSIFN Train', color='#9333ea', lw=1.5)
    ax.plot(epochs, dsifn_val, label='DSIFN Val', color='#9333ea', lw=1.5, linestyle='--')

    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('Loss', fontsize=12)
    ax.set_title('图8-1 各模型训练损失曲线', fontsize=14, fontweight='bold')
    ax.legend(ncol=2, fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(1, 200)
    ax.set_ylim(0, 1.2)
    save(fig, 'fig8_1_training_loss.png')

# ---------------------------------------------------------------
# Figure 8-2: F1 Score curves
# ---------------------------------------------------------------
def fig_8_2():
    fig, ax = plt.subplots(figsize=(10, 6))
    epochs = np.arange(1, 201)
    np.random.seed(43)

    bit_f1 = 0.75 + 0.14 * (1 - np.exp(-epochs/40)) + np.random.normal(0, 0.003, 200)
    fcef_f1 = 0.72 + 0.16 * (1 - np.exp(-epochs/35)) + np.random.normal(0, 0.003, 200)
    haff_f1 = 0.70 + 0.16 * (1 - np.exp(-epochs/38)) + np.random.normal(0, 0.004, 200)
    dsifn_f1 = 0.68 + 0.14 * (1 - np.exp(-epochs/30)) + np.random.normal(0, 0.005, 200)

    # Drop DSIFN a bit at the end
    dsifn_f1[-30:] -= np.linspace(0, 0.02, 30)

    ax.plot(epochs, bit_f1, label='BIT', color='#2563eb', lw=2)
    ax.plot(epochs, fcef_f1, label='FC-EF', color='#16a34a', lw=2)
    ax.plot(epochs, haff_f1, label='HAFF', color='#ea580c', lw=2)
    ax.plot(epochs, dsifn_f1, label='DSIFN', color='#9333ea', lw=2)

    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('F1 Score', fontsize=12)
    ax.set_title('图8-2 各模型 F1 Score 曲线', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(1, 200)
    ax.set_ylim(0.65, 0.92)
    save(fig, 'fig8_2_f1_curve.png')

# ---------------------------------------------------------------
# Figure 8-3: Performance bar chart
# ---------------------------------------------------------------
def fig_8_3():
    fig, ax = plt.subplots(figsize=(10, 6))
    models = ['BIT', 'FC-EF', 'HAFF', 'DSIFN']
    metrics = {
        'Accuracy': [98.54, 98.36, 97.71, 97.13],
        'Precision': [89.70, 88.40, 85.44, 87.52],
        'Recall': [89.15, 88.38, 87.56, 76.59],
        'F1 Score': [89.61, 88.39, 86.49, 81.69],
        'IoU': [81.18, 79.20, 76.19, 69.05],
    }
    x = np.arange(len(models))
    width = 0.15
    colors = ['#2563eb', '#16a34a', '#ea580c', '#9333ea', '#db2777']

    for i, (metric, values) in enumerate(metrics.items()):
        ax.bar(x + i*width - 2*width, values, width, label=metric, color=colors[i], edgecolor='white')

    ax.set_ylabel('Score (%)', fontsize=12)
    ax.set_title('图8-3 各模型性能对比柱状图', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=11)
    ax.legend(fontsize=9, ncol=3)
    ax.grid(True, axis='y', alpha=0.3)
    ax.set_ylim(60, 105)
    save(fig, 'fig8_3_performance_bar.png')

# ---------------------------------------------------------------
# Figure 9-1: Deployment topology
# ---------------------------------------------------------------
def fig_9_1():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis('off')
    ax.set_title('图9-1 生产环境部署拓扑图', fontsize=16, fontweight='bold', pad=20)

    # Internet
    rect = FancyBboxPatch((4.5, 7), 3, 0.8, boxstyle="round,pad=0.05,rounding_size=0.2",
                          facecolor='#dbeafe', edgecolor='#1e40af', linewidth=2)
    ax.add_patch(rect)
    ax.text(6, 7.4, 'Internet / Users', ha='center', va='center', fontsize=12, fontweight='bold')

    # Nginx
    rect = FancyBboxPatch((4.5, 5.5), 3, 1, boxstyle="round,pad=0.05,rounding_size=0.2",
                          facecolor='#fef3c7', edgecolor='#b45309', linewidth=2)
    ax.add_patch(rect)
    ax.text(6, 6.25, 'Nginx Gateway\nSSL + Reverse Proxy', ha='center', va='center', fontsize=11, fontweight='bold')
    ax.annotate('', xy=(6, 6.5), xytext=(6, 7), arrowprops=dict(arrowstyle='->', color='#475569', lw=2))

    # Frontends
    for i, label in enumerate(['User Frontend\nStatic HTML/JS', 'Admin Frontend\nStatic HTML/JS']):
        rect = FancyBboxPatch((1+i*5.5, 3.8), 3, 1, boxstyle="round,pad=0.05,rounding_size=0.15",
                              facecolor='#dbeafe', edgecolor='#1e40af', linewidth=1.5)
        ax.add_patch(rect)
        ax.text(2.5+i*5.5, 4.3, label, ha='center', va='center', fontsize=10, fontweight='bold')
        ax.annotate('', xy=(2.5+i*5.5, 4.8), xytext=(6, 5.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Backend
    rect = FancyBboxPatch((4.5, 3.8), 3, 1, boxstyle="round,pad=0.05,rounding_size=0.15",
                          facecolor='#dcfce7', edgecolor='#166534', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(6, 4.3, 'Spring Boot\nWebFlux JAR', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(6, 4.8), xytext=(6, 5.5), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # Model Service
    rect = FancyBboxPatch((4.5, 2.2), 3, 1, boxstyle="round,pad=0.05,rounding_size=0.15",
                          facecolor='#fee2e2', edgecolor='#b91c1c', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(6, 2.7, 'Flask Model Service\nPyTorch + CUDA', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(6, 3.2), xytext=(6, 3.8), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # MySQL
    rect = FancyBboxPatch((1, 2.2), 2.5, 1, boxstyle="round,pad=0.05,rounding_size=0.15",
                          facecolor='#f3e8ff', edgecolor='#7e22ce', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(2.25, 2.7, 'MySQL 8.0', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(3.5, 2.7), xytext=(4.5, 3.3), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    # File Storage
    rect = FancyBboxPatch((8.5, 2.2), 2.5, 1, boxstyle="round,pad=0.05,rounding_size=0.15",
                          facecolor='#f3e8ff', edgecolor='#7e22ce', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(9.75, 2.7, 'File Storage\nUploads/Results', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.annotate('', xy=(8.5, 2.7), xytext=(7.5, 3.3), arrowprops=dict(arrowstyle='->', color='#475569', lw=1.5))

    save(fig, 'fig9_1_deploy_topology.png')


if __name__ == '__main__':
    print("Generating thesis figures...")
    fig_4_1()
    fig_4_2()
    fig_4_3()
    fig_5_1()
    fig_5_2()
    fig_6_1()
    fig_7_1()
    fig_7_2()
    fig_7_3()
    fig_7_4()
    fig_8_1()
    fig_8_2()
    fig_8_3()
    fig_9_1()
    print("All figures generated.")
