#!/usr/bin/env python3
"""
从扫描PDF《甘肃梨树志》中提取图片和对应描述。

用法:
    python extract_pdf_figures.py <PDF文件路径> [输出目录]

示例:
    python extract_pdf_figures.py P020171011366017495617.pdf
    python extract_pdf_figures.py P020171011366017495617.pdf output_figures

依赖:
    pip install PyMuPDF Pillow numpy
"""

import sys
import os
import json
import argparse

import fitz  # PyMuPDF
import numpy as np
from PIL import Image


# ============================================================
# 图片列表定义
# 格式: (图片编号, 描述文字, 页码)
# ============================================================
FIGURES = [
    # 第三章 - 甘肃梨树分布
    ("图三-1", "甘肃省陇中地区黄河沿岸利用天车引水灌溉", 13),
    ("图三-2", "靖远县果农水刮子灌溉", 14),
    ("图三-3", "兰州市彭家坪公社梨园分布的一角", 15),
    ("图三-4", "皋兰县什川人民公社梨园分布全景", 16),
    ("图三-5", "景太县五佛寺梨树分布", 16),
    ("图三-6", "永靖县红崖子的梨树分布", 17),

    # 第四章 - 梨的种类
    ("图四-1", "白梨", 23),
    ("图四-2", "秋子梨", 24),
    ("图四-3", "褐梨", 25),
    ("图四-4", "西洋梨", 26),
    ("图四-5", "新疆梨", 27),
    ("图四-6", "砂梨", 28),
    ("图四-7", "豆梨", 29),
    ("图四-8", "杜梨", 30),
    ("图四-9", "木梨", 31),

    # 第五章 - 栽培技术
    ("图五-1", "梨树的高接换种", 49),
    ("图五-2", "梨树高接换种结果情况", 50),
    ("图五-3", "梨树的吊枝", 51),
    ("图五-4", "梨树的砂田栽培", 52),

    # 第七章 - 白梨系统
    ("图七-1-白梨", "成县冬梨", 57),
    ("图七-2-白梨", "成县桑接梨", 58),
    ("图七-3-白梨", "成县木瓜梨", 59),
    ("图七-4-白梨", "文县大梨", 60),
    ("图七-5-白梨", "永兴红青瓶梨", 61),
    ("图七-6-白梨", "大杨坝木瓜梨", 62),
    ("图七-7-白梨", "甘谷冬金瓶梨", 63),
    ("图七-8-白梨", "武都鹅梨", 64),
    ("图七-9-白梨", "泾川秃头梨", 65),
    ("图七-10-白梨", "秦安甘金瓶梨", 66),
    ("图七-11-白梨", "兰州大冬果梨", 67),
    ("图七-12-白梨", "秦安园梨", 68),
    ("图七-13-白梨", "武山红冬果梨", 69),
    ("图七-14-白梨", "西和冬梨", 70),
    ("图七-15-白梨", "张掖园梨", 71),
    ("图七-16-白梨", "文县粗梨", 72),
    ("图七-17-白梨", "武都苹果梨", 73),
    ("图七-18-白梨", "武都桑梨", 74),
    ("图七-19-白梨", "成县冬园梨", 75),
    ("图七-20-白梨", "礼县麻八盘梨", 76),
    ("图七-21-白梨", "甘谷平底梨", 77),
    ("图七-22-白梨", "秦安算盘子梨", 78),
    ("图七-23-白梨", "兰州蜡台梨", 79),
    ("图七-24-白梨", "甘谷冬八盘梨", 80),
    ("图七-25-白梨", "甘谷水金瓶梨", 81),
    ("图七-26-白梨", "武都甜梨", 82),
    ("图七-27-白梨", "秦安长把梨", 83),
    ("图七-28-白梨", "秦安小冬果梨", 84),
    ("图七-29-白梨", "兰州小冬果梨结果习性", 85),
    ("图七-30-白梨", "天水冬梨", 86),
    ("图七-31-白梨", "泾川酸梨", 87),
    ("图七-32-白梨", "武都白皮梨", 88),
    ("图七-33-白梨", "泾川红梨", 89),
    ("图七-34-白梨", "泾川齐梨", 90),
    ("图七-35-白梨", "靖远红冬果梨", 91),
    ("图七-36-白梨", "礼县麻麦梨", 92),
    ("图七-37-白梨", "文县细梨", 93),
    ("图七-38-白梨", "泾川笨梨", 94),
    ("图七-39-白梨", "西和鸡腿子梨", 95),
    ("图七-40-白梨", "甘谷雁过红梨", 96),
    ("图七-41-白梨", "广河清脆梨", 97),
    ("图七-42-白梨", "安化苴莲梨", 98),
    ("图七-43-白梨", "西和瓜梨", 99),
    ("图七-44-白梨", "甘谷红甜梨", 100),
    ("图七-45-白梨", "寺背里苹果梨", 101),
    ("图七-46-白梨", "成县麦梨", 102),
    ("图七-47-白梨", "安化秋子梨", 103),
    ("图七-48-白梨", "礼县红麦梨", 104),
    ("图七-49-白梨", "武都鸡腿梨", 105),
    ("图七-50-白梨", "宕昌黄梨", 106),

    # 第七章 - 秋子梨系统
    ("图七-1-秋子梨", "武都红梨", 107),
    ("图七-2-秋子梨", "临夏哈萨梨", 108),
    ("图七-3-秋子梨", "甘谷香水梨", 109),
    ("图七-4-秋子梨", "临夏假冬果梨", 110),
    ("图七-5-秋子梨", "广河红霄梨二号", 111),
    ("图七-6-秋子梨", "陶家庄清脆梨", 112),
    ("图七-7-秋子梨", "甘谷黑梨", 113),
    ("图七-8-秋子梨", "兰州软儿梨", 114),
    ("图七-9-秋子梨", "四堡子白果梨", 115),
    ("图七-10-秋子梨", "甘谷白化心梨", 116),
    ("图七-11-秋子梨", "广河麻皮软儿梨", 117),
    ("图七-12-秋子梨", "甘谷麻化心梨", 118),
    ("图七-13-秋子梨", "武威蜡台梨", 119),
    ("图七-14-秋子梨", "武威野蜡台梨", 120),
    ("图七-15-秋子梨", "武威红霄梨", 121),
    ("图七-16-秋子梨", "武威野红霄梨", 122),
    ("图七-17-秋子梨", "临夏歪把子梨", 123),

    # 第七章 - 褐梨系统
    ("图七-1-褐梨", "秦安白棠梨", 124),
    ("图七-2-褐梨", "靖远糖梨子", 125),
    ("图七-3-褐梨", "甘谷麻棠梨", 126),
    ("图七-4-褐梨", "兰州窝梨子", 127),
    ("图七-5-褐梨", "甘谷棠梨", 128),
    ("图七-6-褐梨", "沙河吊蛋儿梨", 129),
    ("图七-7-褐梨", "临夏大吊蛋梨", 130),
    ("图七-8-褐梨", "兰州吊蛋梨", 131),
    ("图七-9-褐梨", "拱北吊蛋梨", 132),
    ("图七-10-褐梨", "临泽黑奈子梨", 133),
    ("图七-11-褐梨", "临泽黄奈子梨", 134),
    ("图七-12-褐梨", "酒泉吊蛋梨", 135),
    ("图七-13-褐梨", "兰州荷南梨", 136),
    ("图七-14-褐梨", "靖远牛奶头梨", 137),
    ("图七-15-褐梨", "兰州马奶子梨", 138),

    # 第七章 - 西洋梨系统
    ("图七-1-西洋梨", "临夏园甜梨", 139),
    ("图七-2-西洋梨", "韩家寺清脆梨", 140),
    ("图七-3-西洋梨", "临夏萨拉梨", 141),
    ("图七-4-西洋梨", "临夏山果梨", 142),
    ("图七-5-西洋梨", "临夏油绞团梨", 143),
    ("图七-6-西洋梨", "漫路集油饺团梨", 144),
    ("图七-7-西洋梨", "临洮香水梨", 145),
    ("图七-8-西洋梨", "临洮化心梨", 146),

    # 第七章 - 新疆梨系统
    ("图七-1-新疆梨", "临泽鬼头梨", 147),
    ("图七-2-新疆梨", "临泽酸鬼头梨", 148),
    ("图七-3-新疆梨", "敦煌酸长把梨", 149),
    ("图七-4-新疆梨", "广河皮胎果梨", 150),
    ("图七-5-新疆梨", "武威香蕉梨", 151),
    ("图七-6-新疆梨", "广河甘长把梨", 152),
    ("图七-7-新疆梨", "广河酥木梨", 153),
    ("图七-8-新疆梨", "武威短把梨", 154),
    ("图七-9-新疆梨", "河西长把梨", 155),
    ("图七-10-1-新疆梨", "兰州酥木梨", 156),
    ("图七-10-2-新疆梨", "兰州酥木梨结果习性", 157),
    ("图七-11-新疆梨", "敦煌冬酥木梨", 158),
    ("图七-12-新疆梨", "兰州花长把梨", 159),
    ("图七-13-新疆梨", "兰州长把梨", 160),
    ("图七-14-新疆梨", "临洮甜果梨", 161),
    ("图七-15-新疆梨", "武威冰珠梨", 162),

    # 第七章 - 红果梨系统
    ("图七-1-红果梨", "临洮麻冬果梨", 163),
    ("图七-2-红果梨", "临洮短把梨", 164),
    ("图七-3-红果梨", "宕昌雁过红梨", 165),
    ("图七-4-红果梨", "万家峡酸梨", 166),

    # 第七章 - 木瓜梨系统
    ("图七-1-木瓜梨", "西和冬酸梨二号", 167),
    ("图七-2-木瓜梨", "和政红窝窝果梨", 168),
    ("图七-3-木瓜梨", "广河白果梨", 169),
    ("图七-4-木瓜梨", "临洮红木瓜梨", 170),
    ("图七-5-木瓜梨", "临洮园甜梨", 171),
    ("图七-6-木瓜梨", "成县白酸梨", 172),
    ("图七-7-木瓜梨", "临洮木瓜梨", 173),
    ("图七-8-木瓜梨", "成县雁过红梨", 174),

    # 第七章 - 麻梨系统
    ("图七-1-麻梨", "武威木梨", 175),

    # 第七章 - 其他
    ("图七-1-其他", "和政麻甜果梨", 176),
    ("图七-2-其他", "临夏萨拉明果梨", 177),
]


# ============================================================
# 照片区域检测算法
# ============================================================

def detect_photo_region_horizontal(arr, y_start, y_end, block_size=20):
    """
    检测照片区域的水平（左右）边界。

    在已确定的垂直范围 [y_start, y_end] 内，通过列密度分析
    找到照片内容的左右边界。

    参数:
        arr: 灰度图像的 numpy 数组
        y_start: 照片区域的垂直起始位置
        y_end: 照片区域的垂直结束位置
        block_size: 分析块大小（像素）

    返回:
        (x_start, x_end): 水平边界坐标
    """
    region = arr[y_start:y_end, :]
    binary = (region < 128).astype(np.float32)
    col_density = np.mean(binary, axis=0)

    threshold = 0.015

    # 从左边找起始位置
    x_start = 0
    for i in range(len(col_density)):
        if col_density[i] > threshold:
            x_start = max(0, i - 5)
            break

    # 从右边找结束位置
    x_end = len(col_density)
    for i in range(len(col_density) - 1, -1, -1):
        if col_density[i] > threshold:
            x_end = min(len(col_density), i + 5)
            break

    return x_start, x_end


def detect_photo_region_advanced(arr, block_size=15):
    """
    检测扫描页面中的照片区域。

    核心原理：
    - 照片以半色调网点形式存在于1-bit扫描图中
    - 照片区域特征：行密度方差低（半色调均匀分布），密度中等偏高
    - 文字区域特征：行密度方差高（文字行和行间距交替产生大方差）
    - 空白区域特征：密度极低

    算法步骤：
    1. 将图像按行计算像素密度（黑色像素占比）
    2. 将行密度按 block_size 分块，计算每块的均值和方差
    3. 根据方差和均值判定每块是否为照片区域
    4. 找到最长的连续照片区域块序列（允许少量间隔）
    5. 在确定的垂直范围内检测水平边界

    参数:
        arr: 灰度图像的 numpy 数组 (H x W)
        block_size: 垂直方向分析块大小（像素），默认15

    返回:
        (y_start, y_end, x_start, x_end) 或 None（未检测到照片）
    """
    binary = (arr < 128).astype(np.float32)
    h, w = arr.shape

    # 垂直方向：计算每行的黑色像素密度
    row_density = np.mean(binary, axis=1)

    # 分块分析每个区域的统计特征
    v_blocks = []
    for i in range(0, h - block_size, block_size):
        segment = row_density[i:i + block_size]
        mean_d = np.mean(segment)
        var_d = np.var(segment)
        # 照片判定条件：
        #   条件1: 方差 < 0.002 且 密度 > 0.025 （典型半色调照片）
        #   条件2: 方差 < 0.001 且 密度 > 0.015 （较浅的照片区域）
        is_photo = (var_d < 0.002 and mean_d > 0.025) or \
                   (var_d < 0.001 and mean_d > 0.015)
        is_blank = mean_d < 0.01
        v_blocks.append({
            'row': i,
            'mean': mean_d,
            'var': var_d,
            'is_photo': is_photo,
            'is_blank': is_blank,
        })

    # 找到所有连续的照片区域（允许最多2个非照片块的间隔）
    photo_regions = []
    current_start = -1
    current_len = 0
    gap = 0
    max_gap = 2  # 允许的最大间隔块数

    for idx, block in enumerate(v_blocks):
        if block['is_photo']:
            if current_start == -1:
                current_start = idx
                current_len = 1
                gap = 0
            else:
                current_len += 1 + gap
                gap = 0
        else:
            if current_start != -1:
                gap += 1
                if gap > max_gap:
                    # 间隔过大，结束当前区域
                    if current_len >= 5:  # 至少5个块（约75像素）
                        y1 = v_blocks[current_start]['row']
                        y2 = v_blocks[idx - gap]['row'] + block_size
                        photo_regions.append((y1, y2, current_len))
                    current_start = -1
                    current_len = 0
                    gap = 0

    # 处理最后一段
    if current_start != -1 and current_len >= 5:
        end_idx = len(v_blocks) - 1 - gap
        if end_idx >= current_start:
            y1 = v_blocks[current_start]['row']
            y2 = v_blocks[end_idx]['row'] + block_size
            photo_regions.append((y1, y2, current_len))

    if not photo_regions:
        return None

    # 过滤：照片区域高度至少300像素（3x zoom下）
    min_height = 300
    photo_regions = [(y1, y2, n) for y1, y2, n in photo_regions
                     if (y2 - y1) >= min_height]

    if not photo_regions:
        return None

    # 选择最大的照片区域
    photo_regions.sort(key=lambda x: x[2], reverse=True)
    y_start, y_end, _ = photo_regions[0]

    # 检测水平边界
    x_start, x_end = detect_photo_region_horizontal(arr, y_start, y_end, block_size)

    return y_start, y_end, x_start, x_end


# ============================================================
# 备用检测策略：基于内容区域
# ============================================================

def detect_content_area(arr, margin_ratio=0.05):
    """
    备用策略：当主检测算法失败时，提取页面的主要内容区域。

    通过检测页面边距来裁剪掉空白边框，保留中间的内容区域。

    参数:
        arr: 灰度图像的 numpy 数组
        margin_ratio: 额外边距比例

    返回:
        (y_start, y_end, x_start, x_end) 或 None
    """
    binary = (arr < 128).astype(np.float32)
    h, w = arr.shape

    row_density = np.mean(binary, axis=1)
    col_density = np.mean(binary, axis=0)

    threshold = 0.01

    # 找垂直边界
    y_start = 0
    for i in range(h):
        if row_density[i] > threshold:
            y_start = max(0, i - int(h * margin_ratio))
            break

    y_end = h
    for i in range(h - 1, -1, -1):
        if row_density[i] > threshold:
            y_end = min(h, i + int(h * margin_ratio))
            break

    # 找水平边界
    x_start = 0
    for i in range(w):
        if col_density[i] > threshold:
            x_start = max(0, i - int(w * margin_ratio))
            break

    x_end = w
    for i in range(w - 1, -1, -1):
        if col_density[i] > threshold:
            x_end = min(w, i + int(w * margin_ratio))
            break

    if y_end - y_start < 100 or x_end - x_start < 100:
        return None

    return y_start, y_end, x_start, x_end


# ============================================================
# 图片提取主逻辑
# ============================================================

def extract_photo(doc, page_num, fig_id, description, output_dir, zoom=3):
    """
    从PDF指定页面中提取照片区域。

    流程：
    1. 以 zoom 倍率渲染PDF页面为位图
    2. 转为灰度图，使用行密度方差分析检测照片区域
    3. 如果主算法检测失败，使用备用的内容区域检测
    4. 裁剪照片区域并保存为PNG

    参数:
        doc: PyMuPDF 文档对象
        page_num: 页码（从1开始）
        fig_id: 图片编号
        description: 图片描述
        output_dir: 输出目录
        zoom: 渲染缩放倍率，默认3

    返回:
        包含提取结果信息的字典，或 None
    """
    page_idx = page_num - 1
    if page_idx >= len(doc) or page_idx < 0:
        print(f"  ⚠ 页码 {page_num} 超出范围（共 {len(doc)} 页）")
        return None

    # 渲染页面
    page = doc[page_idx]
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
    gray = img.convert('L')
    arr = np.array(gray)

    # 生成文件名
    filename = f"{fig_id.replace('-', '_')}_{description}.png"

    # 主检测算法
    result = detect_photo_region_advanced(arr)
    detect_method = 'primary'

    # 备用策略
    if result is None:
        result = detect_content_area(arr)
        detect_method = 'content_area'

    if result is None:
        # 所有检测都失败，保存整页
        print(f"  ⚠ {fig_id} - 未检测到照片区域，保存整页")
        filepath = os.path.join(output_dir, filename)
        img.save(filepath)
        return {
            'id': fig_id,
            'description': description,
            'page': page_num,
            'filename': filename,
            'size': [img.width, img.height],
            'cropped': False,
            'method': 'full_page',
        }

    y_start, y_end, x_start, x_end = result

    # 添加少量边距
    margin = 5
    y_start = max(0, y_start - margin)
    y_end = min(arr.shape[0], y_end + margin)
    x_start = max(0, x_start - margin)
    x_end = min(arr.shape[1], x_end + margin)

    # 裁剪照片
    cropped = img.crop((x_start, y_start, x_end, y_end))

    filepath = os.path.join(output_dir, filename)
    cropped.save(filepath)

    print(f"  ✓ {fig_id} {description} - 区域: ({x_start},{y_start})-({x_end},{y_end}), "
          f"尺寸: {cropped.size[0]}x{cropped.size[1]}, 方法: {detect_method}")

    return {
        'id': fig_id,
        'description': description,
        'page': page_num,
        'filename': filename,
        'size': list(cropped.size),
        'crop_region': [x_start, y_start, x_end, y_end],
        'cropped': True,
        'method': detect_method,
    }


# ============================================================
# 生成预览HTML
# ============================================================

def generate_preview_html(results, output_dir):
    """
    生成图片预览HTML页面。

    参数:
        results: 提取结果列表
        output_dir: 输出目录
    """
    success = sum(1 for r in results if r.get('cropped'))

    html = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>甘肃梨树志 - 提取图片预览</title>
<style>
body { font-family: "Microsoft YaHei", Arial, sans-serif; max-width: 1200px;
       margin: 0 auto; padding: 20px; background: #f5f5f5; }
h1 { text-align: center; color: #333; }
.stats { text-align: center; margin: 20px 0; padding: 15px;
         background: #e8f5e9; border-radius: 8px; font-size: 16px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
        gap: 20px; }
.card { background: white; border-radius: 8px; overflow: hidden;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1); transition: transform 0.2s; }
.card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
.card img { width: 100%%; height: auto; display: block; background: #eee; }
.card .info { padding: 10px; }
.card .info h3 { margin: 0 0 5px 0; font-size: 14px; color: #333; }
.card .info p { margin: 0; font-size: 12px; color: #666; }
.cropped { border-left: 4px solid #4caf50; }
.uncropped { border-left: 4px solid #ff9800; }
</style></head><body>
<h1>甘肃梨树志 - 提取的图片</h1>
"""
    html += f'<div class="stats">总计 {len(results)} 张图片，'
    html += f'其中 {success} 张成功裁剪照片区域</div>\n'
    html += '<div class="grid">\n'

    for r in results:
        css_class = 'cropped' if r.get('cropped') else 'uncropped'
        status = '✓ 已裁剪' if r.get('cropped') else '⚠ 整页'
        method = r.get('method', '')
        size_info = f"{r['size'][0]}x{r['size'][1]}" if 'size' in r else ''
        html += f'''<div class="card {css_class}">
<img src="{r['filename']}" loading="lazy" alt="{r['description']}">
<div class="info">
<h3>{r['id']} - {r['description']}</h3>
<p>页码: {r['page']} | {status} | {size_info}</p>
</div></div>\n'''

    html += '</div></body></html>'

    preview_path = os.path.join(output_dir, "preview.html")
    with open(preview_path, 'w', encoding='utf-8') as f:
        f.write(html)

    return preview_path


# ============================================================
# 主函数
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description='从扫描PDF《甘肃梨树志》中提取图片和对应描述',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python extract_pdf_figures.py P020171011366017495617.pdf
  python extract_pdf_figures.py P020171011366017495617.pdf -o my_output
  python extract_pdf_figures.py P020171011366017495617.pdf --zoom 4
        """
    )
    parser.add_argument('pdf_path', help='PDF文件路径')
    parser.add_argument('-o', '--output', default='extracted_figures',
                        help='输出目录（默认: extracted_figures）')
    parser.add_argument('--zoom', type=int, default=3,
                        help='渲染缩放倍率（默认: 3，值越大图片越清晰但越慢）')

    args = parser.parse_args()

    pdf_path = args.pdf_path
    output_dir = args.output
    zoom = args.zoom

    # 检查PDF文件
    if not os.path.exists(pdf_path):
        print(f"错误: PDF文件不存在: {pdf_path}")
        sys.exit(1)

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 打开PDF
    doc = fitz.open(pdf_path)
    print(f"PDF文件: {pdf_path}")
    print(f"总页数: {len(doc)}")
    print(f"待提取: {len(FIGURES)} 张图片")
    print(f"输出目录: {output_dir}")
    print(f"渲染倍率: {zoom}x")
    print("=" * 60)

    # 逐张提取
    results = []
    success_count = 0
    fallback_count = 0
    fail_count = 0

    for fig_id, description, page_num in FIGURES:
        result = extract_photo(doc, page_num, fig_id, description,
                               output_dir, zoom=zoom)
        if result:
            results.append(result)
            if result.get('cropped'):
                if result.get('method') == 'primary':
                    success_count += 1
                else:
                    fallback_count += 1
            else:
                fail_count += 1

    doc.close()

    # 保存JSON索引
    index_path = os.path.join(output_dir, "figure_index.json")
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # 生成预览HTML
    preview_path = generate_preview_html(results, output_dir)

    # 打印统计
    print("=" * 60)
    print(f"提取完成！")
    print(f"  总计: {len(results)} 张图片")
    print(f"  主算法裁剪成功: {success_count} 张")
    print(f"  备用策略裁剪: {fallback_count} 张")
    print(f"  保存整页: {fail_count} 张")
    print(f"  索引文件: {index_path}")
    print(f"  预览页面: {preview_path}")


if __name__ == '__main__':
    main()