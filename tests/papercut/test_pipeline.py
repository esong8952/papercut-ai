# tests/papercut/test_pipeline.py
import json

import numpy as np
import pytest
from PIL import Image

# OF 缺失（换机/外发）时整模块优雅 skip，而非 collection error
pytest.importorskip("ornamentforge.current.planar.contract")

from ai.papercut.pipeline import run_pipeline


def _write_png(tmp_path, rgb, name="synthetic.png"):
    p = tmp_path / name
    Image.fromarray(rgb.astype(np.uint8)).save(p)
    return p


def test_pipeline_synthetic_red_square(tmp_path):
    """合成红方块带中央白孔 -> 三文件产出、契约 PASS、labels 覆盖全部 hole。"""
    img = np.full((256, 256, 3), 255, np.uint8)   # 白底
    img[48:208, 48:208] = (200, 20, 30)           # 高彩度红纸方块 160x160
    img[108:148, 108:148] = 255                   # 中央镂空白孔 40x40
    src = _write_png(tmp_path, img)
    out = tmp_path / "run"

    result = run_pipeline(src, out)

    # 契约 PASS（提取 + 锚定后重校验）
    assert result["contract"] == "PASS", result["contract"]
    assert result["ok"] is True

    # 三文件产出
    for name in ("planar_master.json", "grammar_labels.json", "report.md"):
        assert (out / name).exists(), f"缺少产出 {name}"

    master = json.loads((out / "planar_master.json").read_text(encoding="utf-8"))
    grammar = json.loads((out / "grammar_labels.json").read_text(encoding="utf-8"))

    # labels 覆盖全部 hole，且键与 master.holes 一致
    hole_ids = {h["id"] for h in master["holes"]}
    assert hole_ids, "合成图应至少有一个孔洞"
    assert set(grammar["labels"]) == hole_ids

    # 40x40 正方形孔 -> 方孔
    assert set(grammar["labels"].values()) == {"方孔"}

    # 锚定后 semantic_roles 仍覆盖每实体一次，方孔 role 落到孔上
    roles = {r["entity_ref"]: r["role"] for r in master["semantic_roles"]}
    entities = {r["id"] for r in master["closed_regions"]} | hole_ids
    assert set(roles) == entities
    assert all(roles[h] == "方孔" for h in hole_ids)

    # grammar_labels.json 附带指标字段齐全
    for key in ("summary", "paper_components", "min_bridge_px", "median_bridge_px", "working_size"):
        assert key in grammar
    assert grammar["min_bridge_px"] > 0
    assert grammar["min_bridge_px"] <= grammar["median_bridge_px"]
    assert grammar["paper_components"] == 1
    assert grammar["summary"]["total"] == len(hole_ids)

    # report.md 含关键字段
    report = (out / "report.md").read_text(encoding="utf-8")
    for token in ("契约状态", "刻断检测", "单元分布", "待确认", "最细留纸", "中位留纸"):
        assert token in report


def test_pipeline_empty_image_graceful_fail(tmp_path):
    """纯白图 -> 提取契约失败：只写 report.md 优雅退出，不崩溃、不产 master。"""
    white = np.full((256, 256, 3), 255, np.uint8)
    src = _write_png(tmp_path, white, name="white.png")
    out = tmp_path / "run"

    result = run_pipeline(src, out)

    assert result["contract"].startswith("FAIL")
    assert result["ok"] is False
    assert (out / "report.md").exists()
    assert not (out / "planar_master.json").exists()
    assert not (out / "grammar_labels.json").exists()
    assert "Empty master" in (out / "report.md").read_text(encoding="utf-8")