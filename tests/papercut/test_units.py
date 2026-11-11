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

from ai.papercut.anchor import anchor_roles, grammar_summary

def test_anchor_roles_cover_entities():
    master = {"closed_regions":[{"id":"region_0"}],
              "holes":[{"id":"hole_0"},{"id":"hole_1"}],
              "semantic_roles":[], "open_stroke_graph":{"nodes":[],"edges":[]},
              "repeat_groups":[]}
    labels = {"hole_0":"圆点", "hole_1":"待确认"}
    out = anchor_roles(master, labels)
    roles = {r["entity_ref"]: r for r in out["semantic_roles"]}
    assert roles["hole_0"]["role"] == "圆点"
    assert roles["hole_0"]["basis"] == "inferred"
    assert roles["hole_1"]["role"] == "unknown"
    assert roles["region_0"]["role"] == "paper_support"

def test_grammar_summary_counts():
    labels = {"hole_0":"圆点","hole_1":"圆点","hole_2":"待确认"}
    s = grammar_summary(labels)
    assert s["unit_counts"]["圆点"] == 2
    assert s["pending"] == 1