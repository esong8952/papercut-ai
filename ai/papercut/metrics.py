# -*- coding: utf-8 -*-
"""刻纸评估基础指标（纯 CV 模块，不依赖 OrnamentForge）。

输入统一为留纸前景掩膜（>0 即纸），输出可直接 JSON 序列化的标量/dict：
- connectivity：刻断检测（留纸连通分量数，理想=1）
- bridge_stats：留纸厚度（纸骨架 EDT 直径分布，太细会刻断）
- hole_density：镂空密度（孔数 + 孔面积占设计面积比）
"""
import cv2
import numpy as np
from skimage.morphology import skeletonize


def _norm(mask):
    """任意 dtype/取值 -> 0/1 uint8 前景掩膜。"""
    return (np.asarray(mask) > 0).astype(np.uint8)


def connectivity(mask, min_area=50):
    """面积 >= min_area 的 8 连通留纸分量数；>1 表示有碎片，刻完会掉落。"""
    mask = _norm(mask)
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    return int((stats[1:, cv2.CC_STAT_AREA] >= min_area).sum())


def bridge_stats(mask):
    """纸骨架上 EDT 直径（2*距离）的分布统计。空前景回退全 0。"""
    mask = _norm(mask)
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    skel = skeletonize(mask.astype(bool))
    w = 2 * dist[skel]
    if w.size == 0:
        return dict(min=0.0, median=0.0, mean=0.0, std=0.0, p5=0.0, p95=0.0)
    return dict(min=float(w.min()), median=float(np.median(w)), mean=float(w.mean()),
                std=float(w.std()), p5=float(np.percentile(w, 5)), p95=float(np.percentile(w, 95)))


def hole_density(mask, min_hole_area=2):
    """镂空孔 = (1-mask) 的 8 连通分量中不触碰图像边界者（触边的是外部背景/开放切口）。

    孔面积用精确像素计数，与 paper_area 的 mask.sum() 同口径，避免 contourArea
    多边形近似对小孔的系统性高估。空掩膜时唯一背景分量触边 -> 0 孔、比例 0。
    """
    mask = _norm(mask)
    paper_area = int(mask.sum())
    inv = (1 - mask).astype(np.uint8)
    n, _, stats, _ = cv2.connectedComponentsWithStats(inv, 8)
    h, w = mask.shape
    hole_area = 0
    hole_count = 0
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if x == 0 or y == 0 or x + bw >= w or y + bh >= h:
            continue  # 触边 = 外部背景，不是孔
        if area >= min_hole_area:
            hole_area += int(area)
            hole_count += 1
    design_area = paper_area + hole_area
    return dict(hole_count=hole_count, hole_area_total=float(hole_area), paper_area=paper_area,
                hole_area_ratio=hole_area / design_area if design_area > 0 else 0.0)