# -*- coding: utf-8 -*-
"""传承人确认清单生成器：把 LF-11 孔洞几何分类做成可勾选核对的清单。

读 run_dir/grammar_labels.json 拿 labels（hole_id→单元名），调 extract_master(source)
拿工作分辨率像素点阵；对每类已分类单元抽代表孔洞、对待确认单元按面积取 Top20，
从源图裁局部截图（工作坐标按 source/working 比例换算回源图像素），配算法判定 +
关键几何特征 + 传承人勾选框，产出 markdown 清单。实际确认由传承人完成。

用法：python -m ai.papercut.checklist --source <图> --run-dir <目录> [--output <md>]
"""
import argparse
import json
import os
from pathlib import Path

from PIL import Image

from ai.papercut.extract import extract_master
from ai.papercut.units import hole_features
from ai.papercut.anchor import grammar_summary

# 已分类单元的展示顺序（v1 几何鲜明单元）；其余非“待确认”单元名追加在后
_CLASSIFIED_ORDER = ("圆点", "三角", "方孔")
_PENDING = "待确认"
_REP_MAX = 5          # 每类已分类单元最多抽几个代表
_PENDING_TOP = 20     # 待确认按面积降序取前几个


def _representatives(hole_ids, feats, n=_REP_MAX):
    """按面积降序排序后均匀抽 n 个代表（覆盖大/中/小），不足 n 则全取。"""
    ordered = sorted(hole_ids, key=lambda h: feats[h]["area"], reverse=True)
    if len(ordered) <= n:
        return ordered
    idx = [round(i * (len(ordered) - 1) / (n - 1)) for i in range(n)]
    seen, out = set(), []
    for i in idx:
        if i not in seen:
            seen.add(i)
            out.append(ordered[i])
    return out


def _crop_box(points, sx, sy, src_w, src_h, margin_ratio=0.3, min_margin=8):
    """工作坐标包围盒 + 边距 -> 源图像素裁切框 (X0, Y0, X1, Y1)，并夹到图内。"""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    m = max(min_margin, margin_ratio * max(x1 - x0, y1 - y0))
    # 工作坐标加边距后按比例换算回源图像素
    X0 = int(round((x0 - m) * sx))
    Y0 = int(round((y0 - m) * sy))
    X1 = int(round((x1 + m) * sx))
    Y1 = int(round((y1 + m) * sy))
    X0 = max(0, min(X0, src_w - 1))
    Y0 = max(0, min(Y0, src_h - 1))
    X1 = max(X0 + 1, min(X1, src_w))
    Y1 = max(Y0 + 1, min(Y1, src_h))
    return (X0, Y0, X1, Y1)


def _save_crop(img, hid, points, sx, sy, src_w, src_h, crops_dir, out_parent):
    """裁局部截图存 crops/<hid>.png，返回相对 output_md 的 markdown 图片路径。"""
    box = _crop_box(points, sx, sy, src_w, src_h)
    crop_path = crops_dir / f"{hid}.png"
    img.crop(box).save(crop_path)
    rel = os.path.relpath(crop_path, out_parent).replace(os.sep, "/")
    return rel, box


def _fmt_features(f):
    """关键几何特征一行（工作分辨率像素口径）。"""
    return (f"circularity={f['circularity']:.3f} · aspect={f['aspect']:.2f} · "
            f"vertices={int(f['vertices'])} · solidity={f['solidity']:.3f} · "
            f"extent={f['extent']:.3f} · area={f['area']:.1f}px²")


def _entry(hid, unit, f, rel, pending=False, rank=None):
    """单个孔洞的清单条目：局部图 + 判定 + 特征 + 勾选框。"""
    if pending:
        head = f"### {rank}. {hid} · 待确认（请传承人命名）"
        judge = ("- 算法判定：**待确认**（复杂轮廓，可能为鱼鳞 / 月牙 / 锯齿等，"
                 "v1 未强行归类）")
        check = "- 请传承人命名该单元：\n  - [ ] 应为：____"
    else:
        head = f"### {hid} · 算法判定：{unit}"
        judge = f"- 算法判定单元：**{unit}**"
        check = "- 传承人核对：\n  - [ ] 对\n  - [ ] 错，应为：____"
    return (f"{head}\n\n"
            f"![{hid}]({rel})\n\n"
            f"{judge}\n"
            f"- 关键特征：{_fmt_features(f)}\n"
            f"{check}\n")


def _header(source, work_size, src_size, summary, rep_counts, n_pending):
    total = summary["total"]
    classified = summary["classified"]
    pending = summary["pending"]
    pct = (100.0 * classified / total) if total else 0.0
    counts = summary["unit_counts"]
    dist = "、".join(f"{k} {v}" for k, v in counts.items())
    rep_line = "、".join(f"{k} {n} 个" for k, n in rep_counts.items()) or "无"
    ww, wh = work_size
    sw, sh = src_size
    return (
        "# 传承人确认清单 · LF-11\n\n"
        "## 这是什么\n\n"
        "本清单把算法对 LF-11 刻纸孔洞的**几何分类结果**做成可逐条勾选核对的表。"
        "每张局部截图都是从源图真实裁出的孔洞（含周边留纸），配算法判定的单元名与关键几何特征，"
        "请传承人凭手艺经验核对算法判得对不对、给复杂单元命名。\n\n"
        f"- 源图：`{source}`\n"
        f"- 源图分辨率：{sw}×{sh} px；算法工作分辨率：{ww}×{wh} px"
        "（截图已按比例换算回源图像素裁切）\n"
        f"- v1 单元分布：{dist}\n"
        f"- **v1 覆盖率：已分类 {classified}/{total}（{pct:.1f}%），待确认 {pending}**\n\n"
        "> 覆盖率低是诚实结果而非失败：v1 只判几何鲜明的单元（圆点/三角/方孔），"
        "鱼鳞、月牙、锯齿等复杂轮廓一律归入“待确认”，需传承人视觉确认或后续形状模板。"
        "未为美化数字而调整分类阈值。\n\n"
        "## 怎么核对\n\n"
        "1. 看局部截图，辨认这是哪种刻纸单元。\n"
        "2. 对照“算法判定单元”与“关键特征”（circularity 圆度 / aspect 长宽比 / "
        "vertices 顶点数 / solidity 凸度 / extent 矩形填充度 / area 面积）。\n"
        "3. 在勾选框打勾：\n"
        "   - 已分类单元：判对勾 `对`；判错勾 `错` 并在 `应为：____` 后写正确单元名。\n"
        "   - 待确认单元：直接在 `应为：____` 后写该单元的名称（鱼鳞/月牙/锯齿/…）。\n\n"
        "## 本清单抽样\n\n"
        f"- 已分类单元代表：{rep_line}（每类按面积大/中/小均匀抽样，最多 {_REP_MAX} 个）。\n"
        f"- 待确认 Top {n_pending}：按孔洞面积降序取前 {n_pending} 个复杂单元，请传承人命名。\n\n"
        "## 勾选后如何反馈\n\n"
        "把本 md（或勾选后的截图）回传项目组。`应为：____` 后填写的名称将作为语法锚定的"
        " ground truth，用于修正分类器阈值 / 补充形状模板，再回灌到 `grammar_labels.json` "
        "与契约的 `semantic_roles`。\n\n"
        "---\n"
    )


def generate_checklist(source, run_dir, output_md):
    """生成传承人确认清单。返回 dict（output/crops_dir/rep_counts/pending_top/total_crops）。"""
    source = Path(source)
    run_dir = Path(run_dir)
    output_md = Path(output_md)

    grammar = json.loads((run_dir / "grammar_labels.json").read_text(encoding="utf-8"))
    labels = grammar["labels"]
    summary = grammar.get("summary") or grammar_summary(labels)

    result = extract_master(source)
    pixel_contours = result["pixel_contours"]
    work_w, work_h = result["working_size"]

    img = Image.open(source).convert("RGB")   # PIL 载入，中文路径安全
    src_w, src_h = img.size
    sx, sy = src_w / work_w, src_h / work_h

    crops_dir = run_dir / "crops"
    crops_dir.mkdir(parents=True, exist_ok=True)
    output_md.parent.mkdir(parents=True, exist_ok=True)

    feats = {hid: hole_features(pts) for hid, pts in pixel_contours.items()}

    # 已分类单元类型（固定顺序 + 其余非待确认单元名）
    present = {v for v in labels.values()}
    types = [t for t in _CLASSIFIED_ORDER if t in present]
    types += sorted(present - set(_CLASSIFIED_ORDER) - {_PENDING})

    parts = []
    rep_counts = {}
    total_crops = 0
    classified_entries = []
    for t in types:
        ids = [hid for hid, v in labels.items() if v == t and hid in feats]
        reps = _representatives(ids, feats)
        rep_counts[t] = len(reps)
        for hid in reps:
            rel, _ = _save_crop(img, hid, pixel_contours[hid], sx, sy,
                                src_w, src_h, crops_dir, output_md.parent)
            classified_entries.append(_entry(hid, t, feats[hid], rel))
            total_crops += 1

    # 待确认 Top N（按面积降序）
    pending_ids = [hid for hid, v in labels.items() if v == _PENDING and hid in feats]
    pending_sorted = sorted(pending_ids, key=lambda h: feats[h]["area"], reverse=True)
    top = pending_sorted[:_PENDING_TOP]
    pending_entries = []
    for rank, hid in enumerate(top, 1):
        rel, _ = _save_crop(img, hid, pixel_contours[hid], sx, sy,
                            src_w, src_h, crops_dir, output_md.parent)
        pending_entries.append(_entry(hid, _PENDING, feats[hid], rel,
                                      pending=True, rank=rank))
        total_crops += 1

    parts.append(_header(source, result["working_size"], img.size, summary,
                         rep_counts, len(top)))
    parts.append("\n## 一、已分类单元代表（请核对判定对错）\n")
    if classified_entries:
        parts.append("\n".join(classified_entries))
    else:
        parts.append("\n（v1 未判出任何几何鲜明单元。）\n")
    parts.append("\n## 二、待确认 Top %d（按面积降序，请传承人命名）\n" % len(top))
    if pending_entries:
        parts.append("\n".join(pending_entries))
    else:
        parts.append("\n（无待确认单元。）\n")

    output_md.write_text("\n".join(parts), encoding="utf-8")

    return dict(output=str(output_md), crops_dir=str(crops_dir),
                rep_counts=rep_counts, pending_top=len(top),
                total_crops=total_crops, summary=summary)


def main(argv=None):
    parser = argparse.ArgumentParser(description="生成传承人确认清单（代表孔洞截图+判定+勾选）")
    parser.add_argument("--source", required=True, help="源图路径（支持中文路径）")
    parser.add_argument("--run-dir", required=True, help="管线产出目录（含 grammar_labels.json）")
    parser.add_argument("--output", default=None, help="清单 md 路径（默认 run-dir/传承人确认清单.md）")
    args = parser.parse_args(argv)
    run_dir = Path(args.run_dir)
    output = Path(args.output) if args.output else run_dir / "传承人确认清单.md"
    res = generate_checklist(args.source, run_dir, output)
    print(f"清单产出：{res['output']}")
    print(f"已分类代表：{res['rep_counts']}")
    print(f"待确认 Top：{res['pending_top']}")
    print(f"局部截图数：{res['total_crops']}（{res['crops_dir']}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())