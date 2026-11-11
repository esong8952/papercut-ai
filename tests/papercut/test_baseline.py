# tests/papercut/test_baseline.py
"""批量基线 runner 测试：合成小图集（红方块带孔），不依赖真实样本。"""
import json

import numpy as np
from PIL import Image

from ai.papercut.baseline import AGG_KEYS, main, run_baseline


def _save_red_square(path, hole=None, size=300):
    """白底红方块 (200,20,30)，可选居中方孔（白）-> 已知 connectivity=1、hole_count=1。"""
    arr = np.full((size, size, 3), 255, np.uint8)
    arr[50:250, 50:250] = (200, 20, 30)
    if hole is not None:
        lo, hi = hole
        arr[lo:hi, lo:hi] = 255
    Image.fromarray(arr).save(path)


def _make_three(src):
    """3 张已知红方块带孔图（孔径不同 -> 聚合统计有区分度）。"""
    src.mkdir(parents=True, exist_ok=True)
    for name, hole in (("a.png", (120, 180)), ("b.png", (110, 190)), ("c.png", (130, 170))):
        _save_red_square(src / name, hole=hole)
    return src


def test_run_baseline_aggregate_and_outputs(tmp_path):
    src = _make_three(tmp_path / "imgs")
    out = tmp_path / "out"
    result = run_baseline(src, limit=20, output=out)

    assert result["sample_count"] == 3
    assert result["failed_count"] == 0
    assert len(result["per_image"]) == 3
    assert [e["file"] for e in result["per_image"]] == ["a.png", "b.png", "c.png"]
    assert result["params"] == {"work": 2048, "symmetry_angle_step": 1}

    # 每指标聚合含 mean/median/std/min/max
    for key, _ in AGG_KEYS:
        assert key in result["aggregate"], key
        for stat in ("mean", "median", "std", "min", "max"):
            assert stat in result["aggregate"][key], (key, stat)

    # 已知答案：单连通、1 孔、高对称、最细留纸 > 0
    assert result["aggregate"]["connectivity"]["mean"] == 1.0
    assert result["aggregate"]["hole_density.hole_count"]["mean"] == 1.0
    assert result["aggregate"]["symmetry.reflection"]["mean"] > 0.95
    assert result["aggregate"]["bridge.min"]["mean"] > 0.0
    assert result["aggregate"]["hole_density.hole_area_ratio"]["std"] > 0.0  # 孔径不同

    # 产出文件：baseline.json + report.md，JSON 可回读且无 NaN/Inf
    assert (out / "baseline.json").is_file()
    assert (out / "report.md").is_file()
    loaded = json.loads((out / "baseline.json").read_text(encoding="utf-8"))
    assert loaded["sample_count"] == 3 and len(loaded["per_image"]) == 3
    json.dumps(result, allow_nan=False)
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "基线分布" in report and "样本数" in report
    for key, _ in AGG_KEYS:
        assert key in report, key


def test_limit_recursive_deterministic_order(tmp_path):
    """递归扫描 + 排序确定性 + limit 截断；单样本 std=0 不产 NaN。"""
    src = tmp_path / "imgs"
    (src / "sub").mkdir(parents=True)
    for rel in ("a.png", "b.jpg", "d.png", "e.jpeg", "sub/c.png"):
        _save_red_square(src / rel)
    result = run_baseline(src, limit=3, output=tmp_path / "out")
    assert [e["file"] for e in result["per_image"]] == ["a.png", "b.jpg", "d.png"]

    one = run_baseline(src, limit=1, output=tmp_path / "out1")
    assert one["sample_count"] == 1
    assert all(s["std"] == 0.0 for s in one["aggregate"].values())
    json.dumps(one, allow_nan=False)


def test_missing_source_dir_graceful(tmp_path):
    out = tmp_path / "out"
    result = run_baseline(tmp_path / "nope", limit=20, output=out)
    assert "error" in result and "源目录" in result["error"]
    assert not out.exists()  # 不写产出


def test_no_images_graceful(tmp_path):
    src = tmp_path / "empty"
    src.mkdir()
    (src / "notes.txt").write_text("不是图片", encoding="utf-8")
    result = run_baseline(src, limit=20, output=tmp_path / "out")
    assert "error" in result and "未找到" in result["error"]


def test_bad_image_continues_batch(tmp_path):
    """中间一张坏图：记录错误继续跑，失败样本进 report，聚合只算成功样本。"""
    src = tmp_path / "imgs"
    src.mkdir()
    _save_red_square(src / "a_good.png", hole=(120, 180))
    (src / "b_broken.png").write_bytes(b"this is not an image")
    _save_red_square(src / "c_good.png", hole=(120, 180))
    result = run_baseline(src, limit=20, output=tmp_path / "out")

    assert len(result["per_image"]) == 3
    assert result["sample_count"] == 2 and result["failed_count"] == 1
    assert "error" in result["per_image"][1]
    assert result["per_image"][1]["file"] == "b_broken.png"
    assert result["aggregate"]["connectivity"]["mean"] == 1.0
    report = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    assert "失败样本" in report and "b_broken.png" in report


def test_anomalies_flagged_in_report(tmp_path):
    """connectivity>1（两块分离红方块）与全前景回退（饱和纯红）都要在 report 标注。"""
    src = tmp_path / "imgs"
    src.mkdir()
    _save_red_square(src / "normal.png", hole=(120, 180))
    two = np.full((300, 300, 3), 255, np.uint8)
    two[30:120, 30:120] = (200, 20, 30)
    two[180:270, 180:270] = (200, 20, 30)
    Image.fromarray(two).save(src / "two_pieces.png")
    Image.fromarray(np.full((300, 300, 3), (200, 20, 30), np.uint8)).save(src / "saturated.png")

    result = run_baseline(src, limit=20, output=tmp_path / "out")
    assert result["sample_count"] == 3  # 异常样本仍成功测量，只是被标注
    by_file = {e["file"]: e for e in result["per_image"]}
    assert by_file["two_pieces.png"]["connectivity"] == 2
    assert by_file["saturated.png"]["bridge"]["min"] == 0.0

    report = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    assert "异常样本" in report
    assert "two_pieces.png" in report and "connectivity=2>1" in report
    assert "saturated.png" in report and "全前景回退" in report


def test_main_exit_codes(tmp_path):
    """main 只做 argparse+分发：缺目录退出码 1，成功退出码 0。"""
    src = tmp_path / "imgs"
    _make_three(src)
    assert main(["--source-dir", str(tmp_path / "nope"), "--output", str(tmp_path / "o")]) == 1
    assert main(["--source-dir", str(src), "--limit", "1", "--output", str(tmp_path / "o")]) == 0
    assert (tmp_path / "o" / "baseline.json").is_file()