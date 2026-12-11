# 刻纸真实样本基线报告

- 源目录：`D:\des\PR\to circle\样本\导出\图片\00-未标注_卢发良馆孤儿图`
- 扫描规则：递归 jpg/jpeg/png，按相对路径排序取前 20 张
- 指标参数：work=2048, symmetry_angle_step=1
- 样本数：成功 20 / 失败 0（共扫描 20 张）

## 基线分布（成功样本跨样本聚合）

| 指标 | mean | median | std | min | max |
|---|---|---|---|---|---|
| connectivity | 76.6500 | 37.5000 | 122.5509 | 1.0000 | 493.0000 |
| bridge.min | 2.0000 | 2.0000 | 0.0000 | 2.0000 | 2.0000 |
| bridge.median | 25.6558 | 20.3938 | 16.6590 | 8.4000 | 65.5194 |
| hole_density.hole_count | 924.1000 | 708.5000 | 888.4266 | 1.0000 | 3468.0000 |
| hole_density.hole_area_ratio | 0.2158 | 0.1218 | 0.2121 | 0.0004 | 0.7469 |
| symmetry.reflection | 0.5586 | 0.4954 | 0.2226 | 0.2039 | 0.9603 |
| symmetry.rotational | 0.4883 | 0.4684 | 0.2606 | 0.0046 | 0.9361 |

注：std 为总体标准差（ddof=0）。bridge/width_distribution 单位为像素（长边降采样到 work=2048 口径）；symmetry 为 IoU∈[0,1]；hole_area_ratio = 孔面积 / (留纸面积+孔面积)。
width_distribution（线宽分布）的 min/median/mean/std/p5/p95 与 bridge 出自同一骨架 EDT 宽度数组，数值一致，分布见 bridge.min / bridge.median 行；完整直方图见 baseline.json 的 per_image。五指标（connectivity/bridge/hole_density/symmetry/width_distribution）均已覆盖。

## 异常样本（connectivity>1 或 空/全前景回退）

| 文件 | 异常 |
|---|---|
| LF-1.jpeg | connectivity=351>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-10.jpeg | connectivity=493>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-100.jpeg | connectivity=8>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-101.jpeg | connectivity=12>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-102.jpeg | connectivity=8>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-103.jpeg | connectivity=23>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-104.jpeg | connectivity=38>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-105.jpeg | connectivity=37>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-106.jpeg | connectivity=46>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-107.jpeg | connectivity=15>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-108.jpeg | connectivity=71>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-109.png | connectivity=23>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-111.jpeg | connectivity=132>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-112.jpeg | connectivity=75>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-113.jpeg | connectivity=38>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-114.jpeg | connectivity=41>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-115.jpeg | connectivity=118>1（留纸碎片，刻断/拍摄噪声风险） |
| LF-116.png | connectivity=2>1（留纸碎片，刻断/拍摄噪声风险） |

## 失败样本（compute_metrics 异常，已跳过继续跑批）

无失败样本。

## 解读参考（人工核对基线合理性用）

- 真实刻纸对称纹样的 symmetry.reflection 应普遍较高；connectivity 多为 1（>1 提示碎片/刻断或拍摄噪声）。
- bridge.min 为最细留纸宽度，过细提示刻断风险；其跨样本分布应落在合理工艺区间。
- 00-未标注等文件夹含杂背景样本，红纸彩度二值化可能不准：全前景回退（宽度/镂空全0）或异常 connectivity 即二值化失败信号，应如实剔除/标注，不为好看调参。

## 人工核对（目视抽查 LF-11 / LF-1 / LF-107 / LF-10 + 全量 per_image 核对）

1. **样本构成（异常根因）**：本文件夹混三类图——
   - 白底红纸扫描件（LF-11、LF-110）：二值化正确，connectivity=1；
   - 红/玫红纸展柜照片（LF-103–108、LF-113、LF-114 等）：玻璃反光打断细线，
     connectivity 15–75 属拍摄伪影，非真实刻断；
   - 白/银纸+彩色底（LF-1 酒红绒布、LF-10 蓝底）：彩度二值化把"背景当纸"，掩膜反置
     → connectivity 数百（351/493），hole_area_ratio 极小（0.0027）或 ~0.75
     （整张白纸被计为 1 个"孔"）。异常表 18/20 主要由后两类贡献，
     与"杂背景二值化不准"的预期一致，report 能定位到具体文件。
2. **connectivity**：仅 2/20 为 1，不满足"多为 1"——根因是样本源（杂背景+反光），
   非指标错误；白底干净子集上 connectivity=1 成立。后续对照基线应先筛白底件
   （metadata"白底件优_可训练"）再跑。
3. **symmetry**：reflection 均值 0.5586，并非普遍高。对称边框纹样确实高
   （LF-107 0.960、LF-103 0.937、LF-105 0.863）；叙事性构图（LF-11 抱鱼娃娃 0.494、
   LF-110 0.469）本就不对称，反置掩膜样本进一步拉低均值。
   "真实刻纸对称性普遍高"仅对对称纹样子类成立，如实记录。
4. **最细留纸 bridge.min**：20 张恒为 2.0 px = 骨架 EDT 下界（骨架端点邻背景 dist=1），
   在 work=2048 口径下无区分度；bridge.median（mean 25.66、range 8.40–65.52 px）
   才是有信息量的宽度统计。刻断风险评估建议用 median/p5 而非 min。
5. **镂空密度**：hole_count mean 924、max 3468，符合细纹刻纸"千孔"工艺直觉；
   但反置掩膜样本（LF-10 hole_count=1、ratio 0.747）数值无意义，使用前须剔除。
6. **结论**：基线数字如实反映"原始混合样本 + 彩度二值化"的联合产出，未为好看调参。
   作为 AI 生成对照基线前，应先筛白底干净子集重跑；本批保留作杂背景鲁棒性参照。
