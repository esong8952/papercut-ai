# tests/papercut/test_checklist.py
"""传承人确认清单生成器轻量测试：合成数据产出含勾选框的 md + 真实裁图。"""
import re

import cv2
import numpy as np
from PIL import Image

from ai.papercut.pipeline import run_pipeline
from ai.papercut.checklist import generate_checklist


def _synthetic_source(tmp_path):
    """红纸方块 + 圆孔(圆点) + 方孔(方孔) + L形孔(待确认)。"""
    img = np.full((256, 256, 3), 255, np.uint8)      # 白底
    img[32:224, 32:224] = (200, 20, 30)             # 高彩度红纸
    cv2.circle(img, (80, 80), 20, (255, 255, 255), -1)   # 圆孔 -> 圆点
    img[140:180, 60:100] = 255                      # 方孔 -> 方孔
    lpts = np.array([[130, 130], [170, 130], [170, 150],
                     [150, 150], [150, 190], [130, 190]], np.int32)
    cv2.fillPoly(img, [lpts], (255, 255, 255))      # L形 -> 待确认
    p = tmp_path / "synthetic.png"
    Image.fromarray(img).save(p)
    return p


def test_checklist_synthetic_has_checkboxes_and_crops(tmp_path):
    src = _synthetic_source(tmp_path)
    run_dir = tmp_path / "run"
    run_pipeline(src, run_dir)                      # 产出 grammar_labels.json
    out_md = run_dir / "传承人确认清单.md"

    res = generate_checklist(src, run_dir, out_md)

    assert out_md.exists()
    text = out_md.read_text(encoding="utf-8")

    # 勾选框：已分类(对/错) + 待确认(应为)
    assert "- [ ] 对" in text
    assert "- [ ] 错，应为：____" in text
    assert "- [ ] 应为：____" in text
    # 头部说明 + 覆盖率
    for token in ("这是什么", "怎么核对", "覆盖率", "如何反馈"):
        assert token in text, token
    # 已分类代表（圆点/方孔）与待确认命名条目
    assert "算法判定：圆点" in text
    assert "算法判定：方孔" in text
    assert "待确认（请传承人命名）" in text
    assert res["rep_counts"].get("圆点", 0) >= 1
    assert res["rep_counts"].get("方孔", 0) >= 1
    assert res["pending_top"] >= 1

    # 裁图真实存在、非空，且 md 相对路径全部可解析
    crops = list((run_dir / "crops").glob("*.png"))
    assert len(crops) == res["total_crops"] >= 3
    for c in crops:
        assert c.stat().st_size > 0
        w, h = Image.open(c).size
        assert w >= 2 and h >= 2
    refs = re.findall(r"\]\((crops/[^)]+)\)", text)
    assert refs
    for r in refs:
        assert (out_md.parent / r).exists(), r