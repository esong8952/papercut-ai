# tests/papercut/test_metrics.py
import json

import cv2
import numpy as np
from PIL import Image

from ai.papercut.metrics import (connectivity, bridge_stats, hole_density, symmetry,
                                 width_distribution, compute_metrics)


def test_connectivity_single():
    mask = np.zeros((100, 100), np.uint8); mask[20:80, 20:80] = 1
    assert connectivity(mask) == 1


def test_connectivity_two_pieces():
    mask = np.zeros((100, 100), np.uint8); mask[10:30, 10:30] = 1; mask[60:80, 60:80] = 1
    assert connectivity(mask) == 2


def test_bridge_stats_positive():
    mask = np.zeros((100, 100), np.uint8); mask[20:80, 20:80] = 1
    b = bridge_stats(mask)
    assert b["min"] > 0 and b["min"] <= b["median"]


def test_hole_density_one_hole():
    mask = np.zeros((100, 100), np.uint8); mask[10:90, 10:90] = 1; mask[40:60, 40:60] = 0
    h = hole_density(mask)
    assert h["hole_count"] == 1
    assert 0 < h["hole_area_ratio"] < 1


def test_bridge_stats_empty_mask():
    """空前景：骨架为空 -> 全 0 回退，不崩溃。"""
    b = bridge_stats(np.zeros((100, 100), np.uint8))
    assert b["min"] == 0.0 and b["median"] == 0.0


def test_hole_density_empty_mask():
    """空掩膜：唯一背景分量触边被剔除 -> 0 孔、比例 0，不崩溃。"""
    h = hole_density(np.zeros((100, 100), np.uint8))
    assert h["hole_count"] == 0
    assert h["hole_area_ratio"] == 0.0


def test_hole_density_exact_pixel_ratio():
    """口径回归：10x10 孔的真值是 100 像素，比例必须等于 100/25600（contourArea 会高估 ~19%）。"""
    mask = np.ones((160, 160), np.uint8)
    mask[75:85, 75:85] = 0
    h = hole_density(mask)
    assert h["hole_count"] == 1
    assert h["hole_area_total"] == 100.0
    assert h["paper_area"] == 160 * 160 - 100
    assert abs(h["hole_area_ratio"] - 0.00390625) < 1e-6


def test_connectivity_min_area_filters_specks():
    """1px 碎片在 min_area=50 下被排除；min_area=1 时才计入。"""
    mask = np.zeros((100, 100), np.uint8)
    mask[10:40, 10:40] = 1
    mask[60, 60] = 1
    mask[80, 80] = 1
    assert connectivity(mask, min_area=50) == 1
    assert connectivity(mask, min_area=1) == 3


def test_hole_density_solid_block_no_hole():
    """实心无孔块：外部背景触边被剔除 -> 0 孔、比例 0。"""
    h = hole_density(np.ones((100, 100), np.uint8))
    assert h["hole_count"] == 0
    assert h["hole_area_ratio"] == 0.0
    assert h["hole_area_total"] == 0.0
    assert h["paper_area"] == 10000


def test_hole_density_open_cut_at_border_not_hole():
    """贴边开放切口连通外部背景，不算镂空孔。"""
    mask = np.ones((60, 60), np.uint8)
    mask[0:10, 25:35] = 0
    h = hole_density(mask)
    assert h["hole_count"] == 0
    assert h["hole_area_ratio"] == 0.0
    assert h["paper_area"] == 60 * 60 - 100


def test_hole_density_norm_0_255_matches_0_1():
    """_norm 鲁棒：0/255 uint8 与 0/1 uint8 结果完全一致。"""
    m01 = np.zeros((80, 80), np.uint8)
    m01[10:70, 10:70] = 1
    m01[30:36, 30:36] = 0
    m255 = (m01 * 255).astype(np.uint8)
    assert hole_density(m255) == hole_density(m01)


def test_circle_high_symmetry():
    mask = np.zeros((200, 200), np.uint8)
    cv2.circle(mask, (100, 100), 60, 1, -1)
    s = symmetry(mask)
    assert s["reflection"] > 0.95
    assert s["rotational"] > 0.95


def test_square_fourfold():
    mask = np.zeros((200, 200), np.uint8); mask[40:160, 40:160] = 1
    s = symmetry(mask)
    assert s["reflection"] > 0.95
    assert s["rotational"] > 0.95


def test_asymmetric_low():
    """非对称形状反射分应低。

    原规格的凸五边形 [[20,20],[90,30],[150,120],[60,180],[30,90]] 其实近似镜像对称：
    实测 reflection=0.8427，用解析反射顶点 + 6x 超采样栅格化独立复核得 0.8443（最佳轴 61.5°），
    确认不是矩阵 bug 而是该形状本身不够不对称。故保留原 5 个顶点、追加一个凹口顶点 [70,100]
    使其真正非对称（实测 0.6901，独立复核 0.6861），阈值 <0.8 语义不变。
    """
    mask = np.zeros((200, 200), np.uint8)
    pts = np.array([[20, 20], [90, 30], [150, 120], [60, 180], [30, 90], [70, 100]], np.int32)
    cv2.fillPoly(mask, [pts], 1)
    s = symmetry(mask)
    assert s["reflection"] < 0.8


def test_pinwheel_chiral_rotational_not_reflection():
    """手性风车：4 折旋转对称但无反射对称，锁住 reflection/rotational 不串位。

    取一个不对称叶片，绕中心旋转复制 4 份（每份 90°）成风车。圆/方两测试的
    reflection 与 rotational 均 ~1.0，对“反射被误算成旋转/两者结果对调”无鉴别力；
    本图 rotational 高而 reflection 低，实测把反射误算成旋转时 reflection→1.0，
    本断言 ref<0.8 立即失败。实测 rotational=0.9982、reflection=0.4572
    （angle_step=1 细扫 reflection=0.4704，确属手性而非粗扫漏峰）。
    """
    size = 400
    c = size / 2
    mask = np.zeros((size, size), np.uint8)
    blade = np.array([[10, 10], [130, -30], [150, 10], [60, 60], [20, 45]], np.float64) + np.array([c, c])
    for k in range(4):
        R = cv2.getRotationMatrix2D((c, c), 90.0 * k, 1.0)
        pts = np.hstack([blade, np.ones((len(blade), 1))]) @ R.T
        cv2.fillPoly(mask, [np.round(pts).astype(np.int32)], 1)
    s = symmetry(mask)
    assert s["rotational"] > 0.9
    assert s["reflection"] < 0.8


def test_symmetry_empty_mask():
    """空掩膜：所有镜像/旋转仍为空，_iou 并集为空回退 0 -> 反射/旋转均 0.0。"""
    s = symmetry(np.zeros((100, 100), np.uint8))
    assert s["reflection"] == 0.0
    assert s["rotational"] == 0.0


def test_symmetry_large_nonsquare_downsample():
    """>512 非方形对称形（1200x600 画布内居中矩形）触发 sc<1 降采样分支，反射仍高分。

    sc=512/1200≈0.427<1 -> 降采样到 512x256；矩形关于水平/竖直轴镜像自重合，
    实测 reflection=1.0，验证降采样不破坏对称性判定。
    """
    mask = np.zeros((600, 1200), np.uint8)
    mask[100:500, 200:1000] = 1
    s = symmetry(mask)
    assert s["reflection"] > 0.95


def test_width_distribution_histogram():
    mask = np.zeros((100,100), np.uint8); mask[20:80,20:80]=1
    d = width_distribution(mask)
    assert "histogram" in d and "bin_edges" in d
    assert sum(d["histogram"]) > 0


def test_width_distribution_empty_mask():
    """空前景：骨架为空 -> 全 0 直方图/全 0 bin_edges/全 0 bridge 统计，不崩溃。"""
    d = width_distribution(np.zeros((100, 100), np.uint8))
    assert d["histogram"] == [0] * 20
    assert d["bin_edges"] == [0.0] * 21
    for k in ("min", "median", "mean", "std", "p5", "p95"):
        assert d[k] == 0.0


def test_bridge_stats_full_mask():
    """全前景（饱和图二值化失败）：EDT 全为 FLT_MAX，守卫须回退全 0 而非 inf/nan。"""
    b = bridge_stats(np.ones((100, 100), np.uint8))
    assert b == dict(min=0.0, median=0.0, mean=0.0, std=0.0, p5=0.0, p95=0.0)


def test_width_distribution_full_mask():
    """全前景：np.histogram 不得因 inf 抛 ValueError，回退与空前景一致的全 0。"""
    d = width_distribution(np.ones((100, 100), np.uint8))
    assert d["histogram"] == [0] * 20
    assert d["bin_edges"] == [0.0] * 21
    for k in ("min", "median", "mean", "std", "p5", "p95"):
        assert d[k] == 0.0
    json.dumps(d, allow_nan=False)


def test_compute_metrics_keys(tmp_path):
    arr = np.full((300,300,3), 255, np.uint8)
    arr[50:250,50:250] = (200,20,30)
    arr[120:180,120:180] = 255
    p = tmp_path/"syn.png"; Image.fromarray(arr).save(p)
    m = compute_metrics(p)
    for k in ("connectivity","bridge","hole_density","symmetry","width_distribution"):
        assert k in m
    assert m["connectivity"] == 1
    json.dumps(m, allow_nan=False)  # JSON 契约：不得出现 Infinity/NaN


def test_compute_metrics_saturated_red_json(tmp_path):
    """端到端：整幅饱和纯红 (200,20,30) -> 掩膜全 1，五指标仍成功且 JSON 合法。"""
    p = tmp_path / "saturated.png"
    Image.fromarray(np.full((300, 300, 3), (200, 20, 30), np.uint8)).save(p)
    m = compute_metrics(p)
    for k in ("connectivity", "bridge", "hole_density", "symmetry", "width_distribution"):
        assert k in m
    assert m["bridge"] == dict(min=0.0, median=0.0, mean=0.0, std=0.0, p5=0.0, p95=0.0)
    assert m["width_distribution"]["histogram"] == [0] * 20
    json.dumps(m, allow_nan=False)
