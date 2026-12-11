# 刻纸真实样本基线报告

- 源目录：`D:\des\临时\ref-repos\white_bg_samples`
- 扫描规则：递归 jpg/jpeg/png，按相对路径排序取前 30 张
- 指标参数：work=2048, symmetry_angle_step=1
- 样本数：成功 30 / 失败 0（共扫描 30 张）

## 基线分布（成功样本跨样本聚合）

| 指标 | mean | median | std | min | max |
|---|---|---|---|---|---|
| connectivity | 36.7667 | 17.5000 | 58.1410 | 0.0000 | 258.0000 |
| bridge.min | 1.9333 | 2.0000 | 0.3590 | 0.0000 | 2.0000 |
| bridge.median | 12.3671 | 12.3938 | 4.9255 | 0.0000 | 29.1814 |
| hole_density.hole_count | 653.2333 | 469.5000 | 834.1157 | 0.0000 | 3088.0000 |
| hole_density.hole_area_ratio | 0.2013 | 0.2471 | 0.1588 | 0.0000 | 0.4745 |
| symmetry.reflection | 0.3457 | 0.3821 | 0.1680 | 0.0000 | 0.6257 |
| symmetry.rotational | 0.2772 | 0.3365 | 0.1909 | 0.0000 | 0.6158 |

注：std 为总体标准差（ddof=0）。bridge/width_distribution 单位为像素（长边降采样到 work=2048 口径）；symmetry 为 IoU∈[0,1]；hole_area_ratio = 孔面积 / (留纸面积+孔面积)。
width_distribution（线宽分布）的 min/median/mean/std/p5/p95 与 bridge 出自同一骨架 EDT 宽度数组，数值一致，分布见 bridge.min / bridge.median 行；完整直方图见 baseline.json 的 per_image。五指标（connectivity/bridge/hole_density/symmetry/width_distribution）均已覆盖。

## 异常样本（connectivity>1 或 空/全前景回退）

| 文件 | 异常 |
|---|---|
| 00_LF-4.jpeg | connectivity=13>1（留纸碎片，刻断/拍摄噪声风险） |
| 02_LF-14.jpeg | 空前景回退（二值化未找到红纸，指标全0） |
| 05_LF-41.jpeg | connectivity=258>1（留纸碎片，刻断/拍摄噪声风险） |
| 07_LF-43.jpeg | connectivity=9>1（留纸碎片，刻断/拍摄噪声风险） |
| 09_LF-45.png | connectivity=161>1（留纸碎片，刻断/拍摄噪声风险） |
| 11_LF-47.jpeg | connectivity=22>1（留纸碎片，刻断/拍摄噪声风险） |
| 12_LF-48.jpeg | connectivity=2>1（留纸碎片，刻断/拍摄噪声风险） |
| 13_LF-49.jpeg | connectivity=24>1（留纸碎片，刻断/拍摄噪声风险） |
| 14_LF-50.png | connectivity=59>1（留纸碎片，刻断/拍摄噪声风险） |
| 15_LF-51.png | connectivity=108>1（留纸碎片，刻断/拍摄噪声风险） |
| 18_LF-54.jpeg | connectivity=26>1（留纸碎片，刻断/拍摄噪声风险） |
| 19_LF-55.jpeg | connectivity=49>1（留纸碎片，刻断/拍摄噪声风险） |
| 20_LF-56.jpeg | connectivity=46>1（留纸碎片，刻断/拍摄噪声风险） |
| 21_LF-60.jpeg | connectivity=3>1（留纸碎片，刻断/拍摄噪声风险） |
| 22_LF-61.jpeg | connectivity=8>1（留纸碎片，刻断/拍摄噪声风险） |
| 24_LF-68.jpeg | connectivity=38>1（留纸碎片，刻断/拍摄噪声风险） |
| 25_LF-69.jpeg | connectivity=25>1（留纸碎片，刻断/拍摄噪声风险） |
| 26_LF-70.jpeg | connectivity=24>1（留纸碎片，刻断/拍摄噪声风险） |
| 27_LF-71.jpeg | connectivity=150>1（留纸碎片，刻断/拍摄噪声风险） |
| 28_LF-72.jpeg | connectivity=24>1（留纸碎片，刻断/拍摄噪声风险） |
| 29_LF-76.jpeg | connectivity=45>1（留纸碎片，刻断/拍摄噪声风险） |

## 失败样本（compute_metrics 异常，已跳过继续跑批）

无失败样本。

## 解读参考（人工核对基线合理性用）

- 真实刻纸对称纹样的 symmetry.reflection 应普遍较高；connectivity 多为 1（>1 提示碎片/刻断或拍摄噪声）。
- bridge.min 为最细留纸宽度，过细提示刻断风险；其跨样本分布应落在合理工艺区间。
- 00-未标注等文件夹含杂背景样本，红纸彩度二值化可能不准：全前景回退（宽度/镂空全0）或异常 connectivity 即二值化失败信号，应如实剔除/标注，不为好看调参。
