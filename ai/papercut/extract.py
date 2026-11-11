# -*- coding: utf-8 -*-
"""刻纸矢量化提取：颜色二值化 -> 区域/孔洞 -> PlanarMasterV1 契约。

移植自已验证原型 papercut_adapt.py（第 1-4 节），契约校验复用 OrnamentForge。
"""
import sys
from hashlib import sha256
from pathlib import Path

import cv2
import numpy as np

from ai.papercut.binarize import load_rgb, paper_mask

sys.path.insert(0, r"D:\des\临时\ref-repos\OrnamentForge\scripts\runtime\src")
from ornamentforge.current.planar.contract import PlanarMasterV1


def extract_master(path):
    """提取刻纸主契约。返回 {contract, master, paper_components, pixel_contours, working_size}。"""
    path = Path(path)
    rgb = load_rgb(path)
    h, w = rgb.shape[:2]
    factor = 10.0 / max(w, h)  # design units, 与 OrnamentForge 一致
    mask, components = paper_mask(rgb)

    # 纸面主色（取纸像素中位色）
    paper_rgb = [int(np.median(rgb[..., c][mask.astype(bool)])) for c in range(3)]

    # 轮廓提取：区域（外轮廓）+ 孔洞（镂空）
    contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    hier = hierarchy[0]

    def to_design(pts):
        return [[float((p[0] - w / 2) * factor), float((h / 2 - p[1]) * factor)] for p in pts]

    def approx(contour, eps=0.3):
        return cv2.approxPolyDP(contour, eps, True).reshape(-1, 2)

    regions, holes, geometries = [], [], []
    pixel_contours = {}
    region_by_contour = {}
    hole_count = 0

    for i, c in enumerate(contours):
        parent = hier[i][3]
        area = cv2.contourArea(c)
        if parent == -1:  # 外轮廓 = 留纸区域
            if area < 20:
                continue
            pts = approx(c)
            if len(pts) < 3:
                continue
            rid = f"region_{len(regions)}"
            gid = f"geom_{rid}"
            region_by_contour[i] = rid
            geometries.append(dict(id=gid, representation="polyline", closed=True,
                                   data=dict(points=to_design(pts))))
            regions.append(dict(id=rid, geometry_ref=gid, kind="support",
                                palette_ref="paper_red", stroke_width=None))
        else:  # 孔洞 = 刻掉的镂空
            if area < 2 or parent not in region_by_contour:
                continue
            pts = approx(c)
            if len(pts) < 3:
                continue
            hid = f"hole_{hole_count}"
            gid = f"geom_{hid}"
            hole_count += 1
            geometries.append(dict(id=gid, representation="polyline", closed=True,
                                   data=dict(points=to_design(pts))))
            holes.append(dict(id=hid, parent_region=region_by_contour[parent], geometry_ref=gid))
            pixel_contours[hid] = [[int(p[0]), int(p[1])] for p in pts]

    # 组装 PlanarMasterV1 契约
    entities = [r["id"] for r in regions] + [h["id"] for h in holes]
    x0, y0 = -w * factor / 2, -h * factor / 2
    source_hash = sha256(path.read_bytes()).hexdigest()
    master = dict(
        schema_version="PlanarMasterV1",
        route="FIDELITY_RECONSTRUCTION",
        domain=dict(bounds=[x0, y0, -x0, -y0], coordinates="XY_RIGHT_UP"),
        physical_scale=dict(unit="design_unit", millimeters_per_unit=None),
        closed_regions=regions,
        holes=holes,
        open_stroke_graph=dict(state="NOT_EXTRACTED", nodes=[], edges=[]),
        semantic_roles=[dict(entity_ref=e, role=("paper_support" if e.startswith("region") else "cut_hole"),
                             basis="inferred") for e in entities],
        z_order=[dict(entity_ref=e, layer=(0 if e.startswith("region") else 1), basis="declared") for e in entities],
        palette=[dict(id="paper_red", rgb=paper_rgb)],
        repeat_groups=[],
        repeat_transforms=[],
        source_correspondence=[dict(entity_ref=e, source_ref="paper_cut_source",
                                    locator=f"contour/{e}") for e in entities],
        provenance=[dict(id="paper_cut_source", kind="raster_paper_cut", source=str(path),
                         sha256=source_hash,
                         details=dict(method="chroma binarization + RETR_CCOMP region/hole",
                                      chroma_threshold=30, working_size=[w, h],
                                      paper_components=components))],
        editable_geometry_references=geometries,
        qa_state=dict(status="REVIEW_REQUIRED", contract="PASS",
                      limitations=["区域/孔洞为颜色二值化推断，需传承人视觉确认。",
                                   "多色刻纸需分色分层，本原型仅处理单色。",
                                   "刀路为孔洞边界多段线，未做刀缝补偿。"]),
        source_hash=source_hash,
    )

    contract_status = "PASS"
    try:
        validated = PlanarMasterV1.from_dict(master)
        master = validated.to_dict()
    except Exception as e:
        contract_status = f"FAIL: {e}"

    return dict(
        contract=contract_status,
        master=master,
        paper_components=components,
        pixel_contours=pixel_contours,
        working_size=[w, h],
    )