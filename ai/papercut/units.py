# ai/papercut/units.py
import cv2
import numpy as np

def hole_features(points):
    c = np.array(points, dtype=np.float32).reshape(-1, 1, 2)
    area = cv2.contourArea(c)
    peri = cv2.arcLength(c, True)
    circ = 4*np.pi*area/(peri*peri) if peri > 0 else 0.0
    w, h = cv2.minAreaRect(c)[1]
    aspect = max(w, h)/min(w, h) if min(w, h) > 0 else 999.0
    hull_area = cv2.contourArea(cv2.convexHull(c))
    solidity = area/hull_area if hull_area > 0 else 0.0
    verts = len(cv2.approxPolyDP(c, 0.02*peri, True))
    x, y, bw, bh = cv2.boundingRect(c)
    extent = area/(bw*bh) if bw*bh > 0 else 0.0
    return dict(area=area, circularity=circ, aspect=aspect,
                solidity=solidity, vertices=verts, extent=extent)

def classify_hole(points):
    """返回 (单元名, 特征)。v1 仅判几何鲜明单元，其余待确认。"""
    f = hole_features(points)
    if f["circularity"] > 0.82 and f["aspect"] < 1.4:
        return ("圆点", f)
    if f["vertices"] == 3 and f["solidity"] > 0.9:
        return ("三角", f)
    if f["vertices"] == 4 and f["extent"] > 0.82 and f["aspect"] < 1.6:
        return ("方孔", f)
    return ("待确认", f)