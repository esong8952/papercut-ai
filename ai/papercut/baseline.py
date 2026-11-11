# -*- coding: utf-8 -*-
"""批量基线 runner：真实馆藏样本 -> 五指标跨样本聚合分布 + 报告。

CLI：python -m ai.papercut.baseline --source-dir <图目录> --limit 20 --output runs/baseline

- 递归扫 jpg/jpeg/png（按相对路径排序保证确定性），取前 limit 张；
- 每张跑 metrics.compute_metrics（纯 CV，不依赖 OrnamentForge），逐图容错：
  单张异常记录错误继续跑下一张，不让一张坏图中断整批；
- 聚合 mean/median/std/min/max（仅成功样本；std 为总体标准差 ddof=0，单样本=0 不产 NaN）；
- 产出 baseline.json（per_image + aggregate + params + sample_count）与 report.md
  （基线分布表 + 样本数 + 异常样本 + 失败样本）；
- source-dir 缺失/无图：stderr 友好报错并返回 {"error": ...}，不崩溃、不写产出。

width_distribution 的 min/median/mean/std/p5/p95 与 bridge 出自同一骨架 EDT
宽度数组（metrics._width_stats），数值完全一致，故聚合只列 bridge.min/median，
五指标分布均已覆盖；完整直方图见 baseline.json 的 per_image。
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

from ai.papercut.metrics import compute_metrics

WORK = 2048          # 与 compute_metrics 默认一致，记入 params 保证跨批可比
ANGLE_STEP = 1       # 反射轴细扫，避免漏窄对称峰
IMAGE_EXTS = {".jpg", ".jpeg", ".png"}

# 聚合口径：指标路径 -> 从单样本 metrics dict 取数值
AGG_KEYS = (
    ("connectivity", lambda m: m["connectivity"]),
    ("bridge.min", lambda m: m["bridge"]["min"]),
    ("bridge.median", lambda m: m["bridge"]["median"]),
    ("hole_density.hole_count", lambda m: m["hole_density"]["hole_count"]),
    ("hole_density.hole_area_ratio", lambda m: m["hole_density"]["hole_area_ratio"]),
    ("symmetry.reflection", lambda m: m["symmetry"]["reflection"]),
    ("symmetry.rotational", lambda m: m["symmetry"]["rotational"]),
)


def _scan_images(src, limit):
    """递归收集 jpg/jpeg/png（大小写不敏感），按相对路径排序取前 limit 张。"""
    files = [p for p in src.rglob("*")
             if p.is_file() and p.suffix.lower() in IMAGE_EXTS]
    files.sort(key=lambda p: p.relative_to(src).as_posix())
    return files[:limit]


def _aggregate(ok_entries):
    """成功样本 -> 每指标 mean/median/std/min/max；无成功样本返回空 dict。"""
    agg = {}
    if not ok_entries:
        return agg
    for key, get in AGG_KEYS:
        vals = np.array([get(e) for e in ok_entries], dtype=np.float64)
        agg[key] = dict(mean=float(vals.mean()), median=float(np.median(vals)),
                        std=float(vals.std()), min=float(vals.min()), max=float(vals.max()))
    return agg


def _anomalies(entry):
    """单样本异常判据：connectivity>1（碎片）或 空/全前景回退（二值化失败信号）。

    正常掩膜骨架宽度 >= 2px（EDT 最小距离 1），bridge.min==0 当且仅当
    metrics 的空/全前景守卫触发；此时 connectivity==0 为空前景，否则为全前景。
    """
    reasons = []
    conn = entry["connectivity"]
    if conn > 1:
        reasons.append(f"connectivity={conn}>1（留纸碎片，刻断/拍摄噪声风险）")
    if entry["bridge"]["min"] == 0.0:
        if conn == 0:
            reasons.append("空前景回退（二值化未找到红纸，指标全0）")
        else:
            reasons.append("全前景回退（二值化饱和，宽度/镂空指标全0）")
    return reasons


def _fmt(v):
    return f"{v:.4f}"


def _render_report(result, src, limit):
    """基线分布表 + 样本数 + 异常/失败样本 + 解读参考（供人工核对）。"""
    ok = [e for e in result["per_image"] if "error" not in e]
    bad = [e for e in result["per_image"] if "error" in e]
    lines = [
        "# 刻纸真实样本基线报告",
        "",
        f"- 源目录：`{src}`",
        f"- 扫描规则：递归 jpg/jpeg/png，按相对路径排序取前 {limit} 张",
        f"- 指标参数：work={result['params']['work']}, "
        f"symmetry_angle_step={result['params']['symmetry_angle_step']}",
        f"- 样本数：成功 {result['sample_count']} / 失败 {result['failed_count']}"
        f"（共扫描 {len(result['per_image'])} 张）",
        "",
        "## 基线分布（成功样本跨样本聚合）",
        "",
        "| 指标 | mean | median | std | min | max |",
        "|---|---|---|---|---|---|",
    ]
    for key, _ in AGG_KEYS:
        s = result["aggregate"].get(key)
        if s is None:
            lines.append(f"| {key} | - | - | - | - | - |")
        else:
            lines.append(f"| {key} | {_fmt(s['mean'])} | {_fmt(s['median'])} | "
                         f"{_fmt(s['std'])} | {_fmt(s['min'])} | {_fmt(s['max'])} |")
    lines += [
        "",
        "注：std 为总体标准差（ddof=0）。bridge/width_distribution 单位为像素"
        f"（长边降采样到 work={result['params']['work']} 口径）；symmetry 为 IoU∈[0,1]；"
        "hole_area_ratio = 孔面积 / (留纸面积+孔面积)。",
        "width_distribution（线宽分布）的 min/median/mean/std/p5/p95 与 bridge 出自同一"
        "骨架 EDT 宽度数组，数值一致，分布见 bridge.min / bridge.median 行；"
        "完整直方图见 baseline.json 的 per_image。五指标"
        "（connectivity/bridge/hole_density/symmetry/width_distribution）均已覆盖。",
        "",
        "## 异常样本（connectivity>1 或 空/全前景回退）",
        "",
    ]
    flagged = [(e["file"], _anomalies(e)) for e in ok]
    flagged = [(f, r) for f, r in flagged if r]
    if flagged:
        lines += ["| 文件 | 异常 |", "|---|---|"]
        lines += [f"| {f} | {'；'.join(r)} |" for f, r in flagged]
    else:
        lines.append("无异常样本。")
    lines += ["", "## 失败样本（compute_metrics 异常，已跳过继续跑批）", ""]
    if bad:
        lines += ["| 文件 | 错误 |", "|---|---|"]
        lines += [f"| {e['file']} | {e['error']} |" for e in bad]
    else:
        lines.append("无失败样本。")
    lines += [
        "",
        "## 解读参考（人工核对基线合理性用）",
        "",
        "- 真实刻纸对称纹样的 symmetry.reflection 应普遍较高；connectivity 多为 1"
        "（>1 提示碎片/刻断或拍摄噪声）。",
        "- bridge.min 为最细留纸宽度，过细提示刻断风险；其跨样本分布应落在合理工艺区间。",
        "- 00-未标注等文件夹含杂背景样本，红纸彩度二值化可能不准：全前景回退（宽度/镂空全0）"
        "或异常 connectivity 即二值化失败信号，应如实剔除/标注，不为好看调参。",
        "",
    ]
    return "\n".join(lines)


def run_baseline(source_dir, limit, output):
    """主流程：扫描 -> 逐图指标（容错）-> 聚合 -> 写 baseline.json + report.md。

    返回结果 dict；source-dir 缺失/无图时返回 {"error": 消息}（stderr 同步提示），
    不抛异常、不写产出。供测试直接调用。
    """
    src = Path(source_dir)
    if not src.is_dir():
        msg = f"源目录不存在或不是目录：{src}"
        print(msg, file=sys.stderr)
        return {"error": msg}
    files = _scan_images(src, limit)
    if not files:
        msg = f"目录下未找到 jpg/jpeg/png 图片（limit={limit}）：{src}"
        print(msg, file=sys.stderr)
        return {"error": msg}

    per_image = []
    for i, p in enumerate(files, 1):
        rel = p.relative_to(src).as_posix()
        print(f"[{i}/{len(files)}] {rel}", flush=True)
        try:
            m = compute_metrics(p, work=WORK, angle_step=ANGLE_STEP)
        except Exception as e:  # 逐图容错：一张坏图不中断整批
            err = f"{type(e).__name__}: {e}"
            print(f"  失败：{err}", file=sys.stderr, flush=True)
            per_image.append({"file": rel, "error": err})
            continue
        entry = {"file": rel}
        entry.update({k: v for k, v in m.items() if k != "params"})
        per_image.append(entry)

    ok = [e for e in per_image if "error" not in e]
    result = dict(per_image=per_image, aggregate=_aggregate(ok),
                  params=dict(work=WORK, symmetry_angle_step=ANGLE_STEP),
                  sample_count=len(ok), failed_count=len(per_image) - len(ok))

    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    (out / "baseline.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    (out / "report.md").write_text(_render_report(result, src, limit), encoding="utf-8")
    print(f"完成：成功 {result['sample_count']} / 失败 {result['failed_count']}，"
          f"产出 {out / 'baseline.json'} 与 {out / 'report.md'}", flush=True)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="刻纸真实样本批量基线：五指标聚合分布 + 报告（纯 CV）")
    parser.add_argument("--source-dir", required=True,
                        help="图像源目录（递归扫 jpg/jpeg/png，排序取前 limit 张）")
    parser.add_argument("--limit", type=int, default=20, help="最多样本数（默认 20）")
    parser.add_argument("--output", default="runs/baseline",
                        help="输出目录（baseline.json + report.md，默认 runs/baseline）")
    args = parser.parse_args(argv)
    result = run_baseline(args.source_dir, args.limit, args.output)
    return 1 if result.get("error") else 0


if __name__ == "__main__":
    sys.exit(main())