# tests/papercut/test_units.py
import numpy as np
from ai.papercut.units import classify_hole

def circle_pts(cx=50, cy=50, r=20, n=64):
    return [[cx+r*np.cos(t), cy+r*np.sin(t)] for t in np.linspace(0, 2*np.pi, n, endpoint=False)]

def test_circle():
    assert classify_hole(circle_pts())[0] == "圆点"

def test_triangle():
    assert classify_hole([[50,10],[90,90],[10,90]])[0] == "三角"

def test_square():
    assert classify_hole([[10,10],[90,10],[90,90],[10,90]])[0] == "方孔"

def test_irregular_pending():
    pts = [[10,10],[50,10],[50,50],[90,50],[90,90],[10,90]]  # L形，凹形低圆度
    assert classify_hole(pts)[0] == "待确认"