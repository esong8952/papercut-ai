# -*- coding: utf-8 -*-
"""刻纸评估基础指标（纯 CV 模块，不依赖 OrnamentForge）。

输入统一为留纸前景掩膜（>0 即纸），输出可直接 JSON 序列化的标量/dict：
- connectivity：刻断检测（留纸连通分量数，理想=1）
- bridge_stats：留纸厚度（纸骨架 EDT 直径分布，太细会刻断）
- hole_density：镂空密度（孔数 + 孔面积占设计面积比）
- symmetry：对称性（反射轴扫描 / 旋转折叠的最大 IoU）
- width_distribution：线宽分布（骨架 EDT 直径直方图 + bridge 统计）
- compute_metrics：聚合入口（图像路径 -> 五指标 + params 的 JSON dict）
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


def _skeleton_widths(mask):
    """纸骨架上的 EDT 直径数组（2*距离）；空前景守卫返回空数组。

    全前景（二值化失败的饱和图）与空前景同样回退全 0：全 1 掩膜无背景像素，
    distanceTransform 返回 FLT_MAX，2*FLT_MAX 溢出成 inf，统计变 inf/nan 且
    np.histogram 抛 ValueError。不补零边框，以免改变正常掩膜的 EDT 口径。

    bridge_stats 与 width_distribution 共用，避免各处重复写 EDT+骨架逻辑。
    """
    mask = _norm(mask)
    if not mask.any() or mask.all():
        return np.empty(0, dtype=np.float64)
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    skel = skeletonize(mask.astype(bool))
    return 2 * dist[skel]


def _width_stats(w):
    """已算好的宽度数组 -> min/median/mean/std/p5/p95；空数组回退全 0。

    与 _skeleton_widths 配对：EDT+骨架只算一次，多处统计共享同一数组。
    """
    if w.size == 0:
        return dict(min=0.0, median=0.0, mean=0.0, std=0.0, p5=0.0, p95=0.0)
    return dict(min=float(w.min()), median=float(np.median(w)), mean=float(w.mean()),
                std=float(w.std()), p5=float(np.percentile(w, 5)), p95=float(np.percentile(w, 95)))


def bridge_stats(mask):
    """纸骨架上 EDT 直径（2*距离）的分布统计。空/全前景回退全 0。"""
    return _width_stats(_skeleton_widths(mask))


def width_distribution(mask, bins=20):
    """骨架线宽直方图（histogram/bin_edges）+ bridge_stats 统计。

    空/全前景回退：全 0 直方图 + 全 0 bin_edges + 全 0 bridge 统计。
    EDT+骨架只算一次，直方图与 bridge 统计共享同一宽度数组。
    """
    w = _skeleton_widths(mask)
    stats = _width_stats(w)
    if w.size == 0:
        return dict(histogram=[0]*bins, bin_edges=[0.0]*(bins+1), **stats)
    hist, edges = np.histogram(w, bins=bins)
    return dict(histogram=hist.tolist(), bin_edges=edges.tolist(), **stats)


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


def _centroid(mask):
    """前景质心 (cx, cy)；空前景回退到图像中心。"""
    M = cv2.moments(mask)
    if M["m00"] == 0:
        return mask.shape[1] / 2, mask.shape[0] / 2
    return M["m10"] / M["m00"], M["m01"] / M["m00"]


def _iou(a, b):
    """两掩膜前景的交并比；并集为空回退 0。

    输入须为 0/1（_norm 之后）。内部以 >0 判定前景：直接传入 0/255 或灰度/抗锯齿
    掩膜时，任何非零边缘像素都会被静默计入前景，使轮廓边缘膨胀、IoU 失真。
    """
    a = a > 0
    b = b > 0
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def symmetry(mask, angle_step=5, folds=(2, 3, 4, 6, 8), work=512):
    """反射对称 = 绕过质心、倾角 0–180° 的轴镜像后与原图 IoU 的最大值；
    旋转对称 = 绕质心旋转 360/n（n ∈ folds）后 IoU 的最大值。

    长边降采样到 work 以提速（最近邻，保持二值）。轴扫描步长 angle_step 度。

    已知偏差（默认参数为提速牺牲精度，解读基线时注意）：
    - angle_step=5 会漏掉窄对称峰：真实轴落在两采样点之间（如 2.5°）时反射分约低估
      10 个点，细长/尖峰形状更重；
    - work=512 最近邻降采样对细密花边产生混叠，约低 3–4 个点。
    批量基线建议用 angle_step=1，并把 work/angle_step 一并记入结果以保证可比。
    """
    mask = _norm(mask)
    h, w = mask.shape
    sc = work / max(h, w)
    if sc < 1:
        mask = cv2.resize(mask, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_NEAREST)
    cx, cy = _centroid(mask)
    H, W = mask.shape
    best_ref = 0.0
    for theta in range(0, 180, angle_step):
        t = np.deg2rad(theta)
        c2, s2 = np.cos(2 * t), np.sin(2 * t)
        # 关于过 (cx,cy)、倾角 theta 的直线做镜像：p' = R(p-c) + c
        R = np.array([[c2, s2, cx - c2 * cx - s2 * cy],
                      [s2, -c2, cy - s2 * cx + c2 * cy]], np.float32)
        ref = cv2.warpAffine(mask, R, (W, H))
        best_ref = max(best_ref, _iou(mask, ref))
    best_rot = 0.0
    for n in folds:
        Rm = cv2.getRotationMatrix2D((cx, cy), 360.0 / n, 1.0)
        rot = cv2.warpAffine(mask, Rm, (W, H))
        best_rot = max(best_rot, _iou(mask, rot))
    return dict(reflection=best_ref, rotational=best_rot)


def compute_metrics(path, work=2048, angle_step=1):
    """聚合入口：图像路径 -> 五指标 + params 的 JSON 可序列化 dict。

    symmetry 用 angle_step=1（比默认 5 更准，避免漏窄对称峰）；symmetry 自身
    默认参数不改。params 记录 work/symmetry_angle_step，保证基线跨批可比。
    """
    from ai.papercut.binarize import load_rgb, paper_mask
    rgb = load_rgb(path, work=work)
    mask, _ = paper_mask(rgb)
    return dict(connectivity=connectivity(mask), bridge=bridge_stats(mask),
                hole_density=hole_density(mask), symmetry=symmetry(mask, angle_step=angle_step),
                width_distribution=width_distribution(mask),
                params=dict(work=work, symmetry_angle_step=angle_step))
