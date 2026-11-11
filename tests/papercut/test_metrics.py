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
    """空掩膜 findContours 返回 hierarchy=None -> 守卫后 0 孔、比例 0，不崩溃。"""
    h = hole_density(np.zeros((100, 100), np.uint8))
    assert h["hole_count"] == 0
    assert h["hole_area_ratio"] == 0.0