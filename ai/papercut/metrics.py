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
    """内轮廓（hierarchy 父 != -1）即镂空孔：孔数与孔面积/设计面积。空掩膜守卫。"""
    mask = _norm(mask)
    contours, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    holes = []
    if hier is not None:  # 空掩膜时 findContours 返回 hierarchy=None
        holes = [cv2.contourArea(c) for i, c in enumerate(contours)
                 if hier[0][i][3] != -1 and cv2.contourArea(c) >= min_hole_area]
    paper_area = int(mask.sum())
    hole_area = float(sum(holes))
    design_area = paper_area + hole_area
    return dict(hole_count=len(holes), hole_area_total=hole_area, paper_area=paper_area,
                hole_area_ratio=hole_area / design_area if design_area > 0 else 0.0)