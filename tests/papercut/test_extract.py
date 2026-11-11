# tests/papercut/test_extract.py
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

# OF 缺失（换机/外发）时整模块优雅 skip，而非 collection error
pytest.importorskip("ornamentforge.current.planar.contract")

from ai.papercut.extract import extract_master

# 样本路径相对仓库根（tests/papercut/ 上两级），缺失时仅该测试 skip
SRC = (Path(__file__).resolve().parents[2]
       / "样本" / "导出" / "图片" / "00-未标注_卢发良馆孤儿图" / "LF-11.jpeg")


@pytest.mark.skipif(not SRC.exists(), reason=f"样本缺失：{SRC}")
def test_lf11_contract_pass():
    result = extract_master(SRC)
    assert result["contract"] == "PASS"
    m = result["master"]
    assert len(m["closed_regions"]) == 1
    assert len(m["holes"]) > 400
    assert result["paper_components"] == 1   # 刻断检测


def _write_png(tmp_path, rgb, name="synthetic.png"):
    """合成图落盘（PIL 写入，中文路径安全），返回文件路径。"""
    p = tmp_path / name
    Image.fromarray(rgb.astype(np.uint8)).save(p)
    return p


def test_empty_image_graceful_fail(tmp_path):
    """纯白图 -> 空前景：走契约优雅失败通道，不得因 median(空)=NaN 崩溃。"""
    white = np.full((256, 256, 3), 255, np.uint8)
    result = extract_master(_write_png(tmp_path, white))

    assert result["contract"].startswith("FAIL")
    assert "Empty master" in result["contract"]
    assert result["paper_components"] == 0
    assert result["pixel_contours"] == {}
    assert result["working_size"] == [256, 256]
    m = result["master"]
    assert m["closed_regions"] == []
    assert m["holes"] == []
    assert m["editable_geometry_references"] == []


def test_red_square_with_hole(tmp_path):
    """红方块 + 中央白孔 -> 1 region / 1 hole，pixel_contours 为工作分辨率像素系。"""
    img = np.full((256, 256, 3), 255, np.uint8)   # 白底
    img[48:208, 48:208] = (200, 20, 30)           # 高彩度红纸方块 160x160
    img[108:148, 108:148] = 255                   # 中央镂空白孔 40x40
    result = extract_master(_write_png(tmp_path, img))

    assert result["contract"] == "PASS", result["contract"]
    assert result["paper_components"] == 1
    m = result["master"]
    assert len(m["closed_regions"]) == 1
    assert len(m["holes"]) == 1

    region, hole = m["closed_regions"][0], m["holes"][0]
    assert hole["parent_region"] == region["id"]
    assert set(result["pixel_contours"]) == {hole["id"]}   # 键与 holes 的 id 一致

    # 像素坐标系（非 design units）：整数、落在工作分辨率范围内、贴合中央白孔
    w, h = result["working_size"]
    assert (w, h) == (256, 256)
    pts = np.asarray(result["pixel_contours"][hole["id"]])
    assert pts.ndim == 2 and pts.shape[1] == 2 and len(pts) >= 3
    assert np.issubdtype(pts.dtype, np.integer)
    assert pts[:, 0].min() >= 0 and pts[:, 0].max() < w
    assert pts[:, 1].min() >= 0 and pts[:, 1].max() < h
    assert abs(pts[:, 0].mean() - 128) < 4
    assert abs(pts[:, 1].mean() - 128) < 4

    # 角色/层级来自 regions/holes 列表本身，不靠 ID 前缀嗅探
    roles = {r["entity_ref"]: r["role"] for r in m["semantic_roles"]}
    layers = {z["entity_ref"]: z["layer"] for z in m["z_order"]}
    assert roles == {region["id"]: "paper_support", hole["id"]: "cut_hole"}
    assert layers == {region["id"]: 0, hole["id"]: 1}