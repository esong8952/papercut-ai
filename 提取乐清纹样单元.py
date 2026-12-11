# -*- coding: utf-8 -*-
"""
从 样本.xlsx 的馆藏作品名里提取乐清本土纹样单元命名体系。

产出：
  纹样单元清单-提取结果.csv   全部 "X式" 命名条目（原始数据）
  纹样单元清单.md             按类别整理、与项目 UNITS 对照的清单

用法：python 提取乐清纹样单元.py
"""
import openpyxl
import re
import collections
import csv
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(ROOT, '样本', '样本.xlsx')
OUT_CSV = os.path.join(ROOT, '样本', '纹样单元清单-提取结果.csv')
OUT_MD = os.path.join(ROOT, '纹样单元清单.md')

# 项目 src/core/pattern-data.ts 现有 10 个单元（id → 名称）
PROJECT_UNITS = {
    'zhengzi': '正字纹', 'juchi': '锯齿纹', 'renzi': '人字纹', 'gongzi': '工字纹',
    'yueya': '月牙纹', 'bolang': '波浪纹',
    'tianzi': '田字纹', 'guibei': '龟背纹', 'yulin': '鱼鳞纹',
    'juhua': '菊花纹',
}

# 结构参数术语：这些不是单元，而是修饰单元的维度（可进规则表）
PARAMS = {
    '单路': '线数=1（单线）',
    '双路': '线数=2（双线）',
    '单线': '线数=1',
    '双线': '线数=2',
    '空': '镂空（空十字 / 空十套方 / 空肚十字）',
    '实': '实心',
    '杂花': '单元与花卉组合（正字杂花 / 米字杂花）',
    '套方': '方框嵌套（套方菊花 / 空十套方）',
    '间': '间隔穿插（间方 / 八方间六方）',
    '交': '交叉（空十交田 / 米字菱形交田）',
    '回转': '回旋连续（回转花边式 / 如意回转花边式）',
    '花边式': '边框类（单路回纹花边式）',
    '斜': '斜向（丁字斜纹 / 人字斜纹）',
}

# 人工分类：术语 → (类别, 对应的项目单元 id 或 None)
CLS = {
    # 骨架（band）
    '正字杂花': ('骨架', 'zhengzi'), '万字纹': ('骨架', 'zhengzi'), '回纹': ('骨架', 'zhengzi'),
    '单路回纹': ('骨架', 'zhengzi'), '人字斜纹': ('骨架', 'renzi'), '人字甲': ('骨架', 'renzi'),
    '工字杂花': ('骨架', 'gongzi'), '丁字斜纹': ('骨架', None), '月牙': ('骨架', 'yueya'),
    '水波纹': ('骨架', 'bolang'), '水浪杂花': ('骨架', 'bolang'), '花格波纹': ('骨架', 'bolang'),
    '米字花': ('骨架', None), '米字杂花': ('骨架', None), '米字菱形交田': ('骨架', None),
    '井字杂花': ('骨架', None), '十字莲子花': ('骨架', None), '单线莲子花': ('骨架', None),
    '双线莲子花': ('骨架', None), '六角十字': ('骨架', None), '空肚十字': ('骨架', None),
    '四角空十字': ('骨架', None), '空十字杂花': ('骨架', None), '空十字交叉': ('骨架', None),
    '间方': ('骨架', None), '四角方锁': ('骨架', None), '对角方形': ('骨架', None),
    '斗方纹': ('骨架', None), '方形斗纹': ('骨架', None),
    '单双路回纹': ('骨架', 'zhengzi'), '双路回纹': ('骨架', 'zhengzi'),
    '万字回纹': ('骨架', 'zhengzi'), '王字回纹': ('骨架', None),
    '云纹回转': ('骨架', None), '如意回转': ('骨架', None),
    # 底纹（field）
    '龟背': ('底纹', 'guibei'), '单路鱼鳞': ('底纹', 'yulin'), '双路鱼鳞': ('底纹', 'yulin'),
    '冰裂': ('底纹', None), '漏砖墙': ('底纹', None), '漏砖': ('底纹', None),
    '满天星': ('底纹', None), '照眼心': ('底纹', None), '连串金钱': ('底纹', None),
    '八角金钱': ('底纹', None), '空十球纹': ('底纹', None), '空十套方': ('底纹', None),
    '空十交田': ('底纹', None), '斗角双田': ('底纹', None), '菱角织锦': ('底纹', None),
    '复合菱角': ('底纹', None), '八方间六方': ('底纹', None),
    '八角星光间六角空十': ('底纹', None), '蛇纹': ('底纹', None), '柳纹': ('底纹', None),
    '梅花大方胜': ('底纹', None), '十字大方胜': ('底纹', None),
    # 具象主体（motif）
    '菊花': ('主体', 'juhua'), '套方菊花': ('主体', 'juhua'), '海棠花': ('主体', None),
    '葵花': ('主体', None), '方形梅花': ('主体', None), '菱角梅花': ('主体', None),
    '十字梅花': ('主体', None), '双线梅花': ('主体', None), '如意草': ('主体', None),
    '菊花菱角': ('主体', 'juhua'),
    # 装饰/组合
    '四角灯景': ('组合', None), '回转': ('组合', None), '八角杂花': ('组合', None),
}


def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True, read_only=True)
    rows = []
    for ws in wb.worksheets:
        ven = ws.title
        for row in ws.iter_rows(min_row=2, values_only=True):
            r = list(row) + [None] * (7 - len(row))
            t = str(r[2]).strip() if r[2] else ''
            if t:
                rows.append((ven, t, str(r[3]).strip() if r[3] else '', str(r[5]).strip() if r[5] else ''))
    print('作品名总数:', len(rows))
    titles = [r[1] for r in rows]

    pat = re.compile(r'^(.+?)(式|花边式)(之[一二三四五六七八九十]+)?$')
    base = collections.defaultdict(lambda: {'n': 0, 'titles': [], 'authors': set(), 'venues': set(), 'desc': []})
    for ven, t, a, d in rows:
        m = pat.match(t)
        if not m:
            continue
        k = m.group(1)
        b = base[k]
        b['n'] += 1
        if t not in b['titles']:
            b['titles'].append(t)
        if a:
            b['authors'].add(a)
        b['venues'].add(ven.split('-')[0])
        if d and len(b['desc']) < 2:
            b['desc'].append(d[:160])

    with open(OUT_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['单元名', '类别', '对应项目单元', '出现次数', '标题变体', '作者', '场馆', '详情摘录'])
        for k, b in sorted(base.items(), key=lambda x: -x[1]['n']):
            cat, pu = CLS.get(k, ('待核', None))
            w.writerow([k, cat, PROJECT_UNITS.get(pu, '') if pu else '', b['n'],
                        ' / '.join(b['titles']), '、'.join(sorted(b['authors'])[:5]),
                        '/'.join(sorted(b['venues'])), ' ⏐ '.join(b['desc'])])
    print('写入', OUT_CSV)

    # 分类统计
    bycat = collections.defaultdict(list)
    for k, b in base.items():
        cat, pu = CLS.get(k, ('待核', None))
        bycat[cat].append((k, b['n'], pu))
    print()
    for cat in ['骨架', '底纹', '主体', '组合', '待核']:
        items = sorted(bycat.get(cat, []), key=lambda x: -x[1])
        print('【%s】%d 种' % (cat, len(items)))
        for k, n, pu in items:
            mark = '  ← 项目已有 %s' % PROJECT_UNITS[pu] if pu else ''
            print('   %-22s %d%s' % (k, n, mark))

    # 生成 Markdown
    hit = {k for k, b in base.items() if CLS.get(k, (None, None))[1]}
    total = len(base)
    with open(OUT_MD, 'w', encoding='utf-8') as f:
        f.write('# 乐清细纹刻纸 · 纹样单元清单（从馆藏作品名提取）\n\n')
        f.write('> 生成时间：2026-09-26 ｜ 来源：`样本.xlsx`（六个场馆馆藏档案，1938 个有作品名的条目）\n')
        f.write('> 提取口径：作品名中形如「X式 / X花边式 / X式之一」的命名 —— 这是乐清本土的纹样单元命名法。\n')
        f.write('> 用途：第一阶段「纹样单元普查」的访谈底稿。不是外部借来的清单，是馆藏档案里原本就在用的名字。\n\n')
        f.write('## 一句话结论\n\n')
        f.write('从 1938 个馆藏作品名里提取出 **%d 个「X式」命名基部、共 110 条记录**，其中 **%d 个**能直接对上项目现有 10 个单元或作为新增候选。\n' % (total, len(hit)))
        f.write('这批名字（单路／双路／空／套方／杂花／间／交）是乐清自己的结构语汇，比任何外部数据集都更接近第一阶段的产出目标。\n\n')
        for cat, title in [('骨架', '骨架单元（band）'), ('底纹', '底纹单元（field）'),
                           ('主体', '具象主体（motif）'), ('组合', '装饰与组合'), ('待核', '待核（需传承人确认）')]:
            items = sorted(bycat.get(cat, []), key=lambda x: -x[1])
            if not items:
                continue
            f.write('## %s\n\n' % title)
            f.write('| 单元名 | 出现次数 | 标题变体 | 项目对应 |\n|---|---|---|---|\n')
            for k, n, pu in items:
                var = ' / '.join(base[k]['titles'][:4])
                f.write('| %s | %d | %s | %s |\n' % (k, n, var, PROJECT_UNITS[pu] if pu else '—'))
            f.write('\n')
        f.write('## 结构参数术语（不是单元，是可进规则表的维度）\n\n')
        f.write('| 术语 | 含义 |\n|---|---|\n')
        for k, v in PARAMS.items():
            f.write('| %s | %s |\n' % (k, v))
        f.write('\n')
        f.write('## 对既有结论的两处修正\n\n')
        f.write('1. **月牙纹不是缺口**：此前基于 Wényàng 判断"月牙纹在外部数据集里无对应"，但乐清馆藏里确有「月牙式」命名（作品名 `月牙式`），项目 `yueya` 单元有本土依据。\n')
        f.write('2. **鱼鳞纹带路数**：馆藏里有「单路鱼鳞式」「双路鱼鳞式」——项目 `yulin` 单元应补上"路数"这一维度。\n')
        f.write('\n')
        f.write('## 项目现有 10 单元的本土依据核对（数据驱动）\n\n')
        f.write('检索词命中馆藏作品名的实际情况。⚠ 表示项目当前用的名称在馆藏档案里**没有直接对应命名**，需访谈核实口径。\n\n')
        f.write('| 项目单元 | 检索词 | 命中 | 馆藏实效命名 | 判定 |\n|---|---|---|---|---|\n')
        UNIT_PROBE = [
            ('zhengzi', '正字纹', ['正字', '万字'], ['回纹']),
            ('juchi', '锯齿纹', ['锯齿'], []),
            ('renzi', '人字纹', ['人字'], []),
            ('gongzi', '工字纹', ['工字'], []),
            ('yueya', '月牙纹', ['月牙'], []),
            ('bolang', '波浪纹', ['波浪'], ['水波', '水浪', '波纹']),
            ('tianzi', '田字纹', ['田字'], ['交田', '双田']),
            ('guibei', '龟背纹', ['龟背'], []),
            ('yulin', '鱼鳞纹', ['鱼鳞'], []),
            ('juhua', '菊花纹', ['菊花'], []),
        ]
        for uid, uname, exact, alt in UNIT_PROBE:
            e = [t for t in titles if any(k in t for k in exact)]
            a = [t for t in titles if any(k in t for k in alt)] if alt else []
            names = list(dict.fromkeys(e + a))
            hit_n = len(names)
            if e:
                verdict = '✅ 有直接命名'
            elif a:
                verdict = '⚠ 名称口径不同（馆藏用 %s）' % '、'.join(alt)
            else:
                verdict = '⚠ **馆藏无对应命名**'
            f.write('| %s | %s | %d | %s | %s |\n' % (
                uname, '、'.join(exact + alt), hit_n,
                ' / '.join(names[:4]) if names else '—', verdict))
        f.write('\n')
        f.write('### 核对结论（必须带进访谈）\n\n')
        f.write('- **锯齿纹 `juchi`**：馆藏 1938 个作品名里 0 命中。项目 `bestNote` 写的是"老样子十有八九用它压外圈"——这条**没有档案依据**，需要传承人确认乐清到底怎么叫这个收边纹样。\n')
        f.write('- **田字纹 `tianzi`**：0 命中。馆藏里「田」只作为组合成分出现（米字菱形交田、斗角双田、空十交田），没有独立的"田字式"。而项目 `DEFAULT_STATE.core` 默认就是 `tianzi`——这是**默认组合的单元缺档案依据**，优先级最高。\n')
        f.write('- **波浪纹 `bolang`**：0 命中，但"水波纹式 / 水浪杂花式 / 花格波纹式"命中。乐清的叫法是**水波 / 水浪 / 波纹**，不是"波浪"。建议单元名改口径或加别名。\n')
        f.write('- **正字纹 `zhengzi`**：命中来自「正字杂花式」（4 条）与「万字纹式」（4 条），另有回纹族 8 条。三者可能是不同单元，需确认是否并入同一 `zhengzi`。\n')
        f.write('- **月牙纹 `yueya`**：馆藏有「月牙式」，**此前基于 Wényàng 判断的"月牙缺口"不成立**，本土有依据。\n')
        f.write('- **鱼鳞纹 `yulin`**：有「单路鱼鳞式 / 双路鱼鳞式 / 单路鱼鳞纹」，且带**路数**参数。\n')
    print('写入', OUT_MD)


if __name__ == '__main__':
    main()
