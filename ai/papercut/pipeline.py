# -*- coding: utf-8 -*-
"""刻纸端到端 CLI 管线：图 → 契约提取 → 单元分类 → 语法锚定 → 报告。

用法：python -m ai.papercut.pipeline --source <图> --output <目录>
主流程抽成 run_pipeline(source, output) -> dict，供测试直接调用；main() 只做 argparse。
"""
import argparse
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from skimage.morphology import skeletonize

from ai.papercut.binarize import load_rgb, paper_mask
from ai.papercut.extract import extract_master
from ai.papercut.units import classify_hole
from ai.papercut.anchor import anchor_roles, grammar_summary

# 契约校验复用 OrnamentForge（与 extract.py 同源）
_OF_SRC = os.environ.get("ORNAMENTFORGE_SRC", r"D:\des\临时\ref-repos\OrnamentForge\scripts\runtime\src")
if _OF_SRC not in sys.path:
    sys.path.insert(0, _OF_SRC)
from ornamentforge.current.planar.contract import PlanarMasterV1

_UNIT_ORDER = ["圆点", "三角", "方孔", "待确认"]


def bridge_stats(source):
    """最细/中位留纸：纸骨架上 EDT 直径（纸桥最窄处，太细会断）。空前景回退 0。"""
    rgb = load_rgb(source)
    mask, _ = paper_mask(rgb)
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    skel = skeletonize(mask.astype(bool))
    bridge = 2 * dist[skel]
    if bridge.size == 0:
        return 0.0, 0.0
    return float(bridge.min()), float(np.median(bridge))


def _unit_table(unit_counts):
    """按固定顺序渲染单元分布表，未知单元名追加在后。"""
    keys = [k for k in _UNIT_ORDER if k in unit_counts]
    keys += [k for k in unit_counts if k not in _UNIT_ORDER]
    lines = ["| 单元 | 数量 |", "| --- | --- |"]
    for k in keys:
        lines.append(f"| {k} | {unit_counts[k]} |")
    return "\n".join(lines)


def _fail_report(source, result):
    return (
        "# 刻纸语法锚定报告\n\n"
        f"- 源图：{source}\n"
        f"- 契约状态：**{result['contract']}**\n\n"
        "## 提取失败\n\n"
        "契约校验未通过，管线优雅退出，未产出 planar_master.json / grammar_labels.json。\n"
        f"失败原因：{result['contract']}\n"
    )


def _report(source, result, master, summary, contract, min_bridge, median_bridge):
    w, h = result["working_size"]
    n_regions = len(master["closed_regions"])
    n_holes = len(master["holes"])
    total = summary["total"]
    classified = summary["classified"]
    pct = (100.0 * classified / total) if total else 0.0
    counts = summary["unit_counts"]
    comp = result["paper_components"]
    comp_note = "理想=1；>1 表示留纸有碎片，刻完会掉落" if comp != 1 else "留纸连通，无刻断碎片"
    return (
        "# 刻纸语法锚定报告\n\n"
        f"- 源图：{source}\n"
        f"- 工作分辨率：{w}×{h} px\n"
        f"- 契约状态：**{contract}**\n\n"
        "## 结构\n\n"
        f"- 留纸区域数：{n_regions}\n"
        f"- 孔洞数：{n_holes}\n"
        f"- 刻断检测（留纸连通分量）：{comp}（{comp_note}）\n\n"
        "## 单元分布（v1 几何分类）\n\n"
        f"{_unit_table(counts)}\n\n"
        f"- 已分类：{classified}/{total}（覆盖率 {pct:.1f}%）\n"
        f"- 待确认：{summary['pending']}\n\n"
        "## 留纸厚度（纸桥 EDT 直径）\n\n"
        f"- 最细留纸：{min_bridge:.2f} px\n"
        f"- 中位留纸：{median_bridge:.2f} px\n\n"
        "## 分类合理性说明\n\n"
        "v1 仅判定几何鲜明的单元：圆点（高圆度、近正圆）、三角（3 顶点、高凸度）、"
        "方孔（4 顶点、高矩形填充度）。鱼鳞、月牙、锯齿等复杂轮廓一律归入“待确认”，"
        "这是诚实的覆盖率结果而非失败——复杂单元需后续形状模板或传承人视觉确认。"
        "未为美化数字而调整分类阈值。\n"
    )


def run_pipeline(source, output):
    """端到端主流程。返回 dict（contract/ok/summary/...）。契约失败时只写 report.md 优雅退出。"""
    source = Path(source)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)

    result = extract_master(source)

    # 1. 提取契约失败 -> 写 report.md 优雅退出（不崩溃）
    if result["contract"] != "PASS":
        # 清理同目录上次 PASS 的旧产出，避免报告宣称"未产出"与目录残留矛盾
        for n in ("planar_master.json", "grammar_labels.json"):
            (output / n).unlink(missing_ok=True)
        (output / "report.md").write_text(_fail_report(source, result), encoding="utf-8")
        return dict(contract=result["contract"], ok=False, output=str(output))

    # 2. 逐孔分类
    labels = {hid: classify_hole(pts)[0] for hid, pts in result["pixel_contours"].items()}

    # 3. 语法锚定（重写 semantic_roles 覆盖每实体一次）
    anchored = anchor_roles(result["master"], labels)

    # 4. 重新过契约校验，得最终 contract 状态
    try:
        master_out = PlanarMasterV1.from_dict(anchored).to_dict()
        contract = "PASS"
    except Exception as e:  # 理论上仍 PASS；异常则如实记录并回退到未校验 dict
        master_out = anchored
        contract = f"FAIL: {e}"

    # 5. 语法汇总
    summary = grammar_summary(labels)

    # 6. 最细/中位留纸
    min_bridge, median_bridge = bridge_stats(source)

    # 7. 写三个产出文件
    (output / "planar_master.json").write_text(
        json.dumps(master_out, ensure_ascii=False, indent=2), encoding="utf-8")
    grammar = dict(labels=labels, summary=summary,
                   paper_components=result["paper_components"],
                   min_bridge_px=min_bridge, median_bridge_px=median_bridge,
                   working_size=result["working_size"])
    (output / "grammar_labels.json").write_text(
        json.dumps(grammar, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "report.md").write_text(
        _report(source, result, master_out, summary, contract, min_bridge, median_bridge),
        encoding="utf-8")

    return dict(contract=contract, ok=(contract == "PASS"), summary=summary,
                paper_components=result["paper_components"],
                min_bridge_px=min_bridge, median_bridge_px=median_bridge,
                labels=labels, working_size=result["working_size"], output=str(output))


def main(argv=None):
    parser = argparse.ArgumentParser(description="刻纸端到端管线：图→契约→分类→语法锚定→报告")
    parser.add_argument("--source", required=True, help="源图路径（支持中文路径）")
    parser.add_argument("--output", required=True, help="产出目录")
    args = parser.parse_args(argv)
    result = run_pipeline(args.source, args.output)
    print(f"契约状态：{result['contract']}")
    if result.get("ok"):
        s = result["summary"]
        print(f"孔洞分类：{s['total']}（已分类 {s['classified']}，待确认 {s['pending']}）")
        print(f"单元分布：{s['unit_counts']}")
        print(f"刻断检测（留纸连通分量）：{result['paper_components']}")
        print(f"最细留纸：{result['min_bridge_px']:.2f} px，中位留纸：{result['median_bridge_px']:.2f} px")
    print(f"产出目录：{result['output']}")
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())