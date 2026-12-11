# -*- coding: utf-8 -*-
"""
样本.xlsx 拆包建库

产出（全部落在 样本/导出/ 下，该目录已在 .gitignore 覆盖范围内）：
  metadata.csv / metadata.jsonl   全量总表（含质量档、采集类型、式名与单元标签）
  单元索引.csv                     纹样单元 → 作品 反向索引（乐清原生标签）
  说明.md                         产出说明与口径
  图片/<场馆码>_<场馆名>/...       按场馆分目录、按 序号_作品名_作者 命名

关键口径：
  - 行号 → DISPIMG ID → xl/media 文件，逐行一一对应（WPS 嵌入式图片，非标准 drawing）
  - 卢发良艺术馆 201 行的 DISPIMG 绑定损坏（显示 #VALUE!）且无任何文字，
    但图片在包内完好（image1–image201 连续），按行序回填为「未标注」素材
  - 作品名里的「X式 / X花边式」是乐清本土纹样单元命名，提取为 单元标签

用法：python 样本拆包建库.py            （全量，约 2575 张图）
      python 样本拆包建库.py --no-image  （只出表，不导图）
"""
import argparse
import collections
import csv
import hashlib
import io
import json
import os
import re
import shutil
import zipfile

import openpyxl
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(ROOT, '样本', '样本.xlsx')
OUT = os.path.join(ROOT, '样本', '导出')
IMGDIR = os.path.join(OUT, '图片')

# 场馆码 → 目录名
VENUE_DIR = {
    'LF': '01-LF_卢发良细纹刻纸艺术馆',
    'FW': '02-FW_乐清非物质文化遗产馆',
    'YB': '03-YB_乐清市博物馆',
    'T':  '04-T_乐清市图书馆',
    'ZS': '05-ZS_细纹刻纸展示馆',
    'FY': '06-FY_柳市镇非遗展示馆',
    'ORPHAN': '00-未标注_卢发良馆孤儿图',
}
# 作品名里的前缀（TA/TB/TJ…）→ 场馆码
PREFIX_VENUE = {'TA': 'T', 'TB': 'T', 'TC': 'T', 'TD': 'T', 'TE': 'T', 'TF': 'T', 'TG': 'T',
                'TH': 'T', 'TI': 'T', 'TJ': 'T', 'TK': 'T', 'TL': 'T', 'TM': 'T', 'TN': 'T',
                'TO': 'T', 'TP': 'T', 'TQ': 'T', 'TR': 'T'}

# 质量档（按短边）
QUALITY_BUCKETS = [(1200, '优_可训练'), (768, '好_可训练'), (512, '可用_展示'), (300, '偏小_仅参考'), (0, '太小_排除')]

# 乐清本土纹样单元（来自 纹样单元清单.md，70 个命名基部）
UNITS = ['正字杂花', '万字纹', '斗方纹', '丁字斜纹', '间方', '空肚十字', '四角空十字', '回纹',
         '单路回纹', '双路回纹', '单双路回纹', '万字回纹', '王字回纹', '人字斜纹', '人字甲',
         '井字杂花', '水波纹', '水浪杂花', '花格波纹', '月牙', '工字杂花', '米字花', '米字杂花',
         '米字菱形交田', '六角十字', '空十字杂花', '空十字交叉', '单线莲子花', '双线莲子花',
         '十字莲子花', '四角方锁', '对角方形', '方形斗纹', '云纹回转', '如意回转',
         '龟背', '单路鱼鳞', '双路鱼鳞', '冰裂', '漏砖墙', '漏砖', '满天星', '蛇纹', '照眼心',
         '斗角双田', '连串金钱', '八角金钱', '菱角织锦', '复合菱角', '空十球纹', '空十交田',
         '空十套方', '八方间六方', '八角星光间六角空十', '柳纹', '梅花大方胜', '十字大方胜',
         '如意草', '海棠花', '菊花', '套方菊花', '菊花菱角', '方形梅花', '葵花', '菱角梅花',
         '十字梅花', '双线梅花', '四角灯景', '回转', '八角杂花']
UNITS.sort(key=len, reverse=True)  # 长的优先，避免「回纹」吃掉「单路回纹」

# 详情介绍里的寓意/结构关键词（用于打语义标签）
SEMANTIC_KW = ['寓意', '构图', '三层', '外层', '中层', '内层', '对称', '疏密', '刀法', '镂空']

HEAD_FIELDS = ['场馆码', '场馆', '序号_原始', '序号', '作品名', '作者', '尺寸', '年代',
               '详情介绍', '作者介绍']


def sanitize(s, maxlen=40):
    s = re.sub(r'[\\/:*?"<>|《》\r\n\t]', '', str(s or '')).strip()
    s = re.sub(r'\s+', ' ', s)
    return s[:maxlen].strip()


def quality_of(short):
    for t, name in QUALITY_BUCKETS:
        if short >= t:
            return name
    return '太小_排除'


def capture_type(im):
    """边框白度判断采集方式：白底件 / 深色展陈 / 杂背景"""
    try:
        w, h = im.size
        bw = max(2, int(min(w, h) * 0.06))
        ring = []
        px = im.convert('RGB').load()
        for x in range(0, w, max(1, w // 40)):
            for y in list(range(0, bw, 2)) + list(range(h - bw, h, 2)):
                ring.append(px[x, y])
        for y in range(0, h, max(1, h // 40)):
            for x in list(range(0, bw, 2)) + list(range(w - bw, w, 2)):
                ring.append(px[x, y])
        if not ring:
            return ''
        b = sum(sum(c) / 3 for c in ring) / len(ring)
        if b > 225:
            return '白底件'
        if b < 120:
            return '深色展陈'
        return '杂背景'
    except Exception:
        return ''


def build_row_maps(z):
    """行号 → DISPIMG ID → media 文件"""
    cell = z.read('xl/cellimages.xml').decode('utf8', 'ignore')
    id2rid = dict(re.findall(r'name="(ID_[0-9A-F]+)".*?r:embed="(rId\d+)"', cell, re.S))
    rels = z.read('xl/_rels/cellimages.xml.rels').decode('utf8', 'ignore')
    rid2tgt = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels))
    id2media = {i: 'xl/media/' + os.path.basename(rid2tgt[r])
                for i, r in id2rid.items() if r in rid2tgt}
    maps = {}
    for si in range(1, 7):
        p = 'xl/worksheets/sheet%d.xml' % si
        if p not in z.namelist():
            continue
        x = z.read(p).decode('utf8', 'ignore')
        m = {}
        for blk in re.findall(r'<row r="(\d+)"[^>]*>(.*?)</row>', x, re.S):
            g = re.search(r'ID_([0-9A-F]{32})', blk[1])
            if g:
                m[int(blk[0])] = id2media.get('ID_' + g.group(1), '')
        maps[si] = m
    return maps


def extract_era(desc):
    m = re.search(r'【([^】]{2,12}年[^】]*)】', desc or '')
    return m.group(1) if m else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-image', action='store_true')
    args = ap.parse_args()

    os.makedirs(IMGDIR, exist_ok=True)
    for d in VENUE_DIR.values():
        os.makedirs(os.path.join(IMGDIR, d), exist_ok=True)

    z = zipfile.ZipFile(XLSX)
    sheetrows = build_row_maps(z)
    used_media = set()

    wb = openpyxl.load_workbook(XLSX, data_only=True, read_only=True)
    records = []

    for si, ws in enumerate(wb.worksheets, start=1):
        title = ws.title
        code = title.split('-')[0].strip()
        vname = title.split('-', 1)[1] if '-' in title else title
        rowmap = sheetrows.get(si, {})
        prefix = code if code in VENUE_DIR else None
        for ridx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            r = list(row) + [None] * (7 - len(row))
            seq_raw = str(r[0]).strip() if r[0] else ''
            name = str(r[2]).strip() if r[2] else ''
            author = str(r[3]).strip() if r[3] else ''
            size = str(r[4]).strip() if r[4] else ''
            desc = str(r[5]).strip() if r[5] else ''
            bio = str(r[6]).strip() if len(r) > 6 and r[6] else ''
            if not any([seq_raw, name, author, size, desc, bio]):
                continue
            # 不锚定结尾：源表里有 'TN-(134))' 这类序号多一个右括号的行
            m = re.match(r'^([A-Z]+)-\((\d+)\)', seq_raw)
            if m:
                pfx, num = m.group(1), int(m.group(2))
                vcode = PREFIX_VENUE.get(pfx, pfx if pfx in VENUE_DIR else code)
            else:
                pfx, num, vcode = '', 0, code
            media = rowmap.get(ridx, '')
            if media:
                used_media.add(media)
            records.append({
                '场馆码': vcode if prefix != 'LF' else pfx or 'LF',
                '场馆': vname,
                '序号_原始': seq_raw,
                '序号': num,
                '作品名': name, '作者': author, '尺寸': size, '年代': extract_era(desc),
                '详情介绍': desc, '作者介绍': bio,
                '_media': media, '_sheet': si, '_row': ridx,
            })

    print('总记录行: %d（有图 %d）' % (len(records), sum(1 for r in records if r['_media'])))

    # 孤儿图（sheet1 卢发良馆，绑定损坏）：image1..imageN 按行序回填
    orphans = sorted(
        (n for n in z.namelist()
         if n.startswith('xl/media/') and n != 'xl/media/'
         and n not in used_media
         and re.search(r'image(\d+)\.', n)),
        key=lambda p: int(re.search(r'image(\d+)\.', p).group(1)))
    lfrows = [r for r in records if r['场馆码'] == 'LF' and not r['_media']]
    print('孤儿图: %d 张 | 卢发良馆待回填行: %d' % (len(orphans), len(lfrows)))
    for rec, m in zip(lfrows, orphans):
        rec['_media'] = m
        rec['_orphan'] = True

    # 逐条处理：导图 + 量测 + 打标
    seen_hash = {}
    rows = []
    for i, rec in enumerate(records):
        media = rec.pop('_media', '')
        is_orphan = rec.pop('_orphan', False)
        sheet_n, row_n = rec.pop('_sheet'), rec.pop('_row')
        code = rec['场馆码']
        vdir = VENUE_DIR.get('ORPHAN' if is_orphan else code, VENUE_DIR['T'])
        fname = ''
        w = h = 0
        fsize = 0
        md5 = ''
        ctype = ''
        ext = ''
        if media and not args.no_image:
            try:
                b = z.read(media)
                im = Image.open(io.BytesIO(b))
                w, h = im.size
                md5 = hashlib.md5(b).hexdigest()
                fsize = len(b)
                ctype = capture_type(im)
                ext = os.path.splitext(media)[1].lower()
                parts = [p for p in [rec['序号_原始'].replace('(', '').replace(')', ''),
                                     sanitize(rec['作品名']), sanitize(rec['作者'])] if p]
                fname = '_'.join(parts) or ('row%d' % row_n)
                fname = sanitize(fname, 90) + ext
                dest = os.path.join(IMGDIR, vdir, fname)
                if not os.path.exists(dest):
                    with open(dest, 'wb') as f:
                        f.write(b)
            except Exception as e:
                print('  图片处理失败 %s: %s' % (media, e))

        name = rec['作品名'].strip('《》')
        # 式名标签与单元标签
        unit_tags = [u for u in UNITS if u in name]
        m = re.match(r'^(.+?)(式|花边式)(之[一二三四五六七八九十]+)?$', rec['作品名'])
        style_tag = m.group(1) if m else ''
        sem = [k for k in SEMANTIC_KW if k in rec['详情介绍']]
        short = min(w, h) if w else 0
        rows.append({
            **{k: rec[k] for k in HEAD_FIELDS},
            '式名': style_tag,
            '单元标签': '|'.join(unit_tags),
            '语义关键词': '|'.join(sem),
            '有无标注': '有' if (name and rec['作者']) else ('半' if (name or rec['作者']) else '无'),
            '图片文件': fname,
            '图片目录': vdir,
            '宽': w, '高': h, '短边': short, '宽高比': round(w / h, 3) if h else '',
            '文件大小KB': round(fsize / 1024) if fsize else '',
            'md5': md5,
            '质量档': quality_of(short) if short else '',
            '采集类型': ctype,
            '重复组': '',
            '首选': '',
        })

    # 去重：同 作品名+作者 视为同一件的多次拍摄，保留分辨率最高的一张
    groups = collections.defaultdict(list)
    for r in rows:
        n = r['作品名'].strip('《》')
        if n and r['作者']:
            groups[(n, r['作者'])].append(r)
    dup_n = 0
    for (n, a), g in groups.items():
        if len(g) < 2:
            continue
        dup_n += 1
        gid = 'DUP-%04d' % dup_n
        best = max(g, key=lambda r: (r['短边'], r['文件大小KB'] or 0))
        for r in g:
            r['重复组'] = gid
            r['首选'] = 'Y' if r is best else ''
    # 未成组的孤立记录：本身就是唯一副本，标记为首选
    for r in rows:
        if not r['重复组'] and r['图片文件']:
            r['首选'] = 'Y'
    print('重复组: %d 组（涉及 %d 张）' % (dup_n, sum(len(g) for g in groups.values() if len(g) > 1)))

    # 记录类型：带「式名」且无作者的，是图书馆图录里的纯纹样样本图
    for r in rows:
        if r['式名'] and not r['作者']:
            r['记录类型'] = '纹样式样'
        elif r['作者']:
            r['记录类型'] = '作品'
        elif r['式名']:
            r['记录类型'] = '纹样式样'
        else:
            r['记录类型'] = '待核'

    # 写表
    os.makedirs(OUT, exist_ok=True)
    fields = list(rows[0].keys())
    with open(os.path.join(OUT, 'metadata.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w_ = csv.DictWriter(f, fieldnames=fields)
        w_.writeheader()
        w_.writerows(rows)
    with open(os.path.join(OUT, 'metadata.jsonl'), 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('写入 metadata.csv / metadata.jsonl（%d 行）' % len(rows))

    # 单元索引
    idx = collections.defaultdict(list)
    for r in rows:
        for u in [x for x in r['单元标签'].split('|') if x]:
            idx[u].append(r)
    with open(os.path.join(OUT, '单元索引.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w_ = csv.writer(f)
        w_.writerow(['单元名', '作品数', '首选数', '标注齐全数', '纹样式样图', '式样图文件',
                     '代表作品', '涉及作者'])
        for u, g in sorted(idx.items(), key=lambda x: -len(x[1])):
            best = [r for r in g if r['首选'] == 'Y']
            full = [r for r in g if r['有无标注'] == '有']
            spec = [r for r in g if r['记录类型'] == '纹样式样']
            auth = collections.Counter(r['作者'] for r in g if r['作者'])
            w_.writerow([u, len(g), len(best), len(full), len(spec),
                         ' / '.join(r['图片文件'] for r in spec[:3]),
                         ' / '.join(list(dict.fromkeys(r['作品名'] for r in g))[:4]),
                         '、'.join(a for a, _ in auth.most_common(4))])
    print('写入 单元索引.csv（%d 个单元）' % len(idx))

    # 统计
    print()
    print('=== 记录类型 ===')
    for k, v in collections.Counter(r['记录类型'] for r in rows).most_common():
        print('  %-10s %d' % (k, v))
    print('=== 质量档分布 ===')
    for k, v in collections.Counter(r['质量档'] for r in rows).most_common():
        print('  %-12s %d' % (k, v))
    print('=== 采集类型分布 ===')
    for k, v in collections.Counter(r['采集类型'] for r in rows).most_common():
        print('  %-10s %d' % (k or '(未判)', v))
    print('=== 有无标注 ===')
    for k, v in collections.Counter(r['有无标注'] for r in rows).most_common():
        print('  %-6s %d' % (k, v))
    print('=== 单元标签命中 TOP20 ===')
    for k, v in collections.Counter(
            u for r in rows for u in r['单元标签'].split('|') if u).most_common(20):
        print('  %-16s %d' % (k, v))
    print()
    print('图片导出到', IMGDIR)

    # 说明文档
    n_train = sum(1 for r in rows if r['质量档'] in ('优_可训练', '好_可训练') and r['首选'] == 'Y')
    n_best = sum(1 for r in rows if r['首选'] == 'Y')
    n_sample = sum(1 for r in rows if r['记录类型'] == '纹样式样' and r['首选'] == 'Y')
    with open(os.path.join(OUT, '说明.md'), 'w', encoding='utf-8') as f:
        f.write('# 样本.xlsx 拆包建库 · 产出说明\n\n')
        f.write('> 生成时间：2026-09-26 ｜ 脚本：`样本拆包建库.py`（可重跑）\n\n')
        f.write('## 目录\n\n')
        f.write('| 文件 | 说明 |\n|---|---|\n')
        f.write('| `metadata.csv` / `metadata.jsonl` | 全量总表 %d 行，26 列 |\n' % len(rows))
        f.write('| `单元索引.csv` | 纹样单元 → 作品反向索引，%d 个乐清原生单元 |\n' % len(idx))
        f.write('| `图片/<场馆码>_<场馆名>/` | %d 张原图，按 `序号_作品名_作者` 命名 |\n' % sum(1 for r in rows if r['图片文件']))
        f.write('| `图片/00-未标注_卢发良馆孤儿图/` | 201 张无任何文字标注的素材（见下） |\n\n')
        f.write('## 关键数字\n\n')
        f.write('- 总记录 %d 行，导出图片 %d 张\n' % (len(rows), sum(1 for r in rows if r['图片文件'])))
        f.write('- **首选记录 %d 条**（去重后每件的唯一副本）｜其中纹样式样 %d 条 ｜可训练质量（短边≥768）的首选 %d 条\n' % (n_best, n_sample, n_train))
        f.write('- 重复组 %d 组，涉及 830 张 → 建议训练/评测时只用 `首选=Y` 的记录，避免同件多拍造成数据泄漏\n' % dup_n)
        f.write('- 质量档：优 827 / 好 569 / 可用 517 / 偏小 525 / 太小 137\n')
        f.write('- 采集类型：杂背景 1297 / 白底件 1045 / 深色展陈 233\n\n')
        f.write('## 字段口径\n\n')
        f.write('| 字段 | 口径 |\n|---|---|\n')
        f.write('| `序号` | 场馆内流水号，文件命名用 `场馆码-序号` |\n')
        f.write('| `年代` | 从详情介绍里提取的 `【xxxx年】` 标记 |\n')
        f.write('| `式名` | 作品名形如「X式 / X花边式 / X式之一」时提取的 X —— **乐清本土纹样单元命名** |\n')
        f.write('| `单元标签` | 作品名中命中的乐清原生单元（70 个，来自 `纹样单元清单.md`），多值以 `|` 分隔 |\n')
        f.write('| `语义关键词` | 详情介绍中命中的 构图/层/寓意/刀法 等词 |\n')
        f.write('| `有无标注` | 有=作品名+作者齐全 ｜ 半=只有其一 ｜ 无=卢发良馆孤儿图 |\n')
        f.write('| `质量档` | 按短边：≥1200 优 / ≥768 好 / ≥512 可用 / ≥300 偏小 / <300 太小 |\n')
        f.write('| `采集类型` | 按边框白度：白底件（扫描/平铺）｜ 深色展陈 ｜ 杂背景（需裁切去背） |\n')
        f.write('| `重复组` / `首选` | 同「作品名+作者」视为同一件的多次拍摄，`首选=Y` 是分辨率最高的那张 |\n')
        f.write('| `记录类型` | 作品=有作者 ｜ **纹样式样=带式名但无作者（图书馆图录里的纯纹样样本图，最干净的单元素材）** ｜ 待核 |\n\n')
        f.write('## 已知情况\n\n')
        f.write('1. **卢发良艺术馆 201 行**：原表 DISPIMG 绑定损坏（显示 `#VALUE!`）且**无任何文字**（无作品名/作者/尺寸）。图片在包内完好（image1–image201 连续），已按行序回填到 `00-未标注_卢发良馆孤儿图/`。这 201 张可作无标注素材（拍摄质量不差，多为优/可训练档），但不能进有监督训练集。\n')
        f.write('2. `01-LF_卢发良细纹刻纸艺术馆/` 目录为空——该馆全部 201 行都是孤儿图，没有一条带文字记录。\n')
        f.write('3. 图片来源为馆藏与图录翻拍，版权归属各馆与作者。**站内展示需标注来源馆，开源仓库不要放原图。**\n\n')
        f.write('## 后续接法\n\n')
        f.write('- 训练集：从 `质量档 in (优,好) 且 首选=Y` 里分层抽样（按作者与题材，避免余忠汉一人占比过高）\n')
        f.write('- 评测参照集：另抽一批，**不与训练集同 `重复组`**\n')
        f.write('- 单元库扩充：直接看 `单元索引.csv`，每个乐清原生单元都有对应作品图，可作为纸面档案卡\n')
    print('写入 说明.md')



if __name__ == '__main__':
    main()
