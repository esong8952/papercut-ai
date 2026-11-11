# tests/papercut/test_checklist.py
"""传承人确认清单生成器轻量测试：合成数据产出含勾选框的 md + 真实裁图。"""
import json
import re

import cv2
import numpy as np
import pytest
from PIL import Image

# OF 缺失（换机/外发）时整模块优雅 skip，而非 collection error
pytest.importorskip("ornamentforge.current.planar.contract")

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


def test_checklist_downsample_crop_matches_source(tmp_path):
    """>2048 大图降采样：checklist 工作→源像素换算必须把裁图落在源图正确区域。

    3000px 源图（工作分辨率降到 2048，sx=sy≈1.465），红方块带已知位置的 200px
    方孔；裁图为无损 PNG，必须与源图对应区域逐像素一致，守住跨模块坐标数学。
    """
    side = 3000
    img = np.full((side, side, 3), 255, np.uint8)      # 白底
    img[300:2700, 300:2700] = (200, 20, 30)            # 红纸方块
    img[1000:1200, 1800:2000] = 255                    # 方孔：源 bbox x[1800,2000) y[1000,1200)
    src = tmp_path / "big.png"
    Image.fromarray(img).save(src)

    run_dir = tmp_path / "run"
    run_pipeline(src, run_dir)
    grammar = json.loads((run_dir / "grammar_labels.json").read_text(encoding="utf-8"))
    assert grammar["working_size"] == [2048, 2048]     # 确实走了 >2048 降采样

    out_md = run_dir / "清单.md"
    res = generate_checklist(src, run_dir, out_md)
    assert res["rep_counts"] == {"方孔": 1}
    assert res["total_crops"] == 1

    crop = np.array(Image.open(run_dir / "crops" / "hole_0.png").convert("RGB"))
    ch, cw = crop.shape[:2]
    # 孔 200px + 每侧 30% 边距≈60px -> 裁图边长≈320px（容轮廓近似/取整误差）
    assert abs(cw - 320) <= 12 and abs(ch - 320) <= 12

    # 期望裁图原点：孔 bbox (1800,1000) 外扩边距 60 -> (1740,940)。
    # 在其小邻域内搜索逐像素精确匹配，确认裁图确实来自源图该区域。
    src_arr = np.array(Image.open(src).convert("RGB"))
    found = None
    for dy in range(-10, 11):
        for dx in range(-10, 11):
            X0, Y0 = 1740 + dx, 940 + dy
            if np.array_equal(src_arr[Y0:Y0 + ch, X0:X0 + cw], crop):
                found = (X0, Y0)
                break
        if found:
            break
    assert found is not None, "裁图与源图期望区域不一致：工作→源坐标换算错误"

    # 语义 sanity：裁图中心是白孔，四角是红纸边距
    assert tuple(crop[ch // 2, cw // 2]) == (255, 255, 255)
    for cy, cx in ((0, 0), (0, cw - 1), (ch - 1, 0), (ch - 1, cw - 1)):
        assert tuple(crop[cy, cx]) == (200, 20, 30)