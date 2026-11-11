# tests/papercut/test_metrics.py
import numpy as np

from ai.papercut.metrics import connectivity, bridge_stats, hole_density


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