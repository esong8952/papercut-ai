# -*- coding: utf-8 -*-
"""
生成纹样单元档案卡（第一阶段访谈底稿）

数据来源：
  - 样本/导出/单元索引.csv   单元 → 作品/式样图 反向索引
  - 样本/导出/metadata.csv   全量元数据
  - 纹样单元清单.md          单元分类（骨架/底纹/主体/组合）

产出（样本/导出/单元档案卡/）：
  - 单元档案卡.csv        每单元一行，含式样图、代表作品、项目对应、待确认栏位
  - 单元档案卡.html       A4 竖版，每单元一页，可直接浏览器打印
  - 单元档案卡.md         纯文本版，便于复制进其他文档

用法：python 生成单元档案卡.py
"""
import csv
import html
import os
import re
import collections

ROOT = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(ROOT, '样本', '导出')
OUT = os.path.join(EXP, '单元档案卡')

# 项目现有 10 单元（名称 → id），用于在卡上对照
PROJECT_UNITS = {
    '正字纹': 'zhengzi', '锯齿纹': 'juchi', '人字纹': 'renzi', '工字纹': 'gongzi',
    '月牙纹': 'yueya', '波浪纹': 'bolang', '田字纹': 'tianzi', '龟背纹': 'guibei',
    '鱼鳞纹': 'yulin', '菊花纹': 'juhua',
}
# 乐清原生单元名 → 项目现有单元名（来自 提取乐清纹样单元.py 的 CLS 归类）
NATIVE_TO_PROJECT = {
    '正字杂花': '正字纹', '万字纹': '正字纹', '回纹': '正字纹', '单路回纹': '正字纹',
    '双路回纹': '正字纹', '单双路回纹': '正字纹', '万字回纹': '正字纹',
    '人字斜纹': '人字纹', '人字甲': '人字纹',
    '工字杂花': '工字纹',
    '月牙': '月牙纹',
    '水波纹': '波浪纹', '水浪杂花': '波浪纹', '花格波纹': '波浪纹',
    '龟背': '龟背纹',
    '单路鱼鳞': '鱼鳞纹', '双路鱼鳞': '鱼鳞纹',
    '菊花': '菊花纹', '套方菊花': '菊花纹', '菊花菱角': '菊花纹',
}
# 项目 10 单元的档案依据判定（来自 纹样单元清单.md 核对结论）
PROJECT_VERDICT = {
    '正字纹': '✅ 有依据（正字杂花式 4 / 万字纹式 4 / 回纹族 8）——三者是否同一单元待确认',
    '锯齿纹': '⚠ 馆藏 0 命中，项目 bestNote「老样子十有八九用它压外圈」无档案依据',
    '人字纹': '✅ 有依据（人字斜纹式 / 人字甲式）',
    '工字纹': '✅ 有依据（工字杂花式）',
    '月牙纹': '✅ 有依据（月牙式）',
    '波浪纹': '⚠ 名称口径不同，「波浪」0 命中，馆藏用「水波 / 水浪 / 波纹」',
    '田字纹': '⚠ 无独立命名，田仅作组合成分（交田 / 双田）；且 DEFAULT_STATE.core 默认就是它',
    '龟背纹': '✅ 有依据（龟背式之一~之四）',
    '鱼鳞纹': '✅ 有依据（单路鱼鳞式 / 双路鱼鳞式 / 单路鱼鳞纹），带路数参数',
    '菊花纹': '✅ 有依据（菊花式之一二 / 套方菊花式 / 菊花菱角花边式）',
}


def parse_md_categories():
    """从 纹样单元清单.md 解析单元 → 类别"""
    p = os.path.join(ROOT, '纹样单元清单.md')
    t = open(p, encoding='utf-8').read()
    cat_of = {}
    sections = [('骨架单元（band）', '骨架'), ('底纹单元（field）', '底纹'),
                ('具象主体（motif）', '主体'), ('装饰与组合', '组合')]
    lines = t.split('\n')
    cur = None
    for ln in lines:
        s = ln.strip()
        for head, cat in sections:
            if s.startswith('## ' + head):
                cur = cat
        if cur and s.startswith('|') and not s.startswith('|---') and '单元名' not in s:
            cells = [c.strip() for c in s.strip('|').split('|')]
            if cells and cells[0] and not cells[0].startswith('单元名'):
                cat_of[cells[0]] = cur
    return cat_of


def main():
    os.makedirs(OUT, exist_ok=True)
    cat_of = parse_md_categories()

    idx = list(csv.DictReader(open(os.path.join(EXP, '单元索引.csv'), encoding='utf-8-sig')))
    meta = list(csv.DictReader(open(os.path.join(EXP, 'metadata.csv'), encoding='utf-8-sig')))

    # 单元 → 记录
    by_unit = collections.defaultdict(list)
    for r in meta:
        for u in [x for x in r['单元标签'].split('|') if x]:
            by_unit[u].append(r)

    rows = []
    for i, r in enumerate(sorted(idx, key=lambda x: -int(x['作品数'])), start=1):
        u = r['单元名']
        recs = by_unit.get(u, [])
        best = [x for x in recs if x['首选'] == 'Y']
        spec = [x for x in recs if x['记录类型'] == '纹样式样']
        works = list(dict.fromkeys(x['作品名'] for x in recs if x['作品名']))
        authors = collections.Counter(x['作者'] for x in recs if x['作者'])
        sizes = [x['尺寸'] for x in recs if x['尺寸']]
        proj = NATIVE_TO_PROJECT.get(u, '')
        if not proj:
            # 未直接对应的单元，看它是否属于项目已有单元的同族（本项目骨架族的一支）
            proj = ''
        rows.append({
            '编号': 'U%02d' % i,
            '单元名': u,
            '类别': cat_of.get(u, '待定'),
            '出现次数': r['作品数'],
            '首选数': r['首选数'],
            '式样图数': r['纹样式样图'],
            '主式样图': spec[0]['图片文件'] if spec else (best[0]['图片文件'] if best else ''),
            '主式样图目录': spec[0]['图片目录'] if spec else (best[0]['图片目录'] if best else ''),
            '全部式样图': r['式样图文件'],
            '代表作品': ' / '.join(works[:4]),
            '涉及作者': '、'.join(a for a, _ in authors.most_common(6)),
            '常见尺寸': ' / '.join(sizes[:3]),
            '项目对应单元': proj,
            '项目口径判定': PROJECT_VERDICT.get(NATIVE_TO_PROJECT.get(u, ''), '—'),
            '乐清叫法': u,
            '常用圈层': '',
            '常见搭配': '',
            '忌讳搭配': '',
            '刀法讲究': '',
            '寓意': '',
            '变体与别名': '',
            '传承人确认': '',
            '备注': '',
        })

    # CSV
    with open(os.path.join(OUT, '单元档案卡.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print('写入 单元档案卡.csv（%d 张）' % len(rows))

    # Markdown
    with open(os.path.join(OUT, '单元档案卡.md'), 'w', encoding='utf-8') as f:
        f.write('# 乐清细纹刻纸 · 纹样单元档案卡\n\n')
        f.write('> 生成时间：2026-09-26 ｜ 共 %d 个单元 ｜ 来源：`样本.xlsx` 六馆馆藏档案\n' % len(rows))
        f.write('> 「待确认」各行留空，访谈时由传承人填写。\n\n')
        for r in rows:
            f.write('---\n\n## %s %s（%s）\n\n' % (r['编号'], r['单元名'], r['类别']))
            f.write('- 馆藏出现：%s 条（首选 %s）｜式样图 %s 张\n' % (r['出现次数'], r['首选数'], r['式样图数']))
            f.write('- 代表作品：%s\n' % (r['代表作品'] or '—'))
            f.write('- 涉及作者：%s\n' % (r['涉及作者'] or '—'))
            f.write('- 常见尺寸：%s\n' % (r['常见尺寸'] or '—'))
            f.write('- 式样图：`%s`\n' % r['主式样图'])
            if r['项目对应单元']:
                f.write('- 项目现有单元：**%s** —— %s\n' % (r['项目对应单元'], r['项目口径判定']))
            f.write('\n| 待确认项 | 传承人填写 |\n|---|---|\n')
            for k in ['乐清叫法', '常用圈层', '常见搭配', '忌讳搭配', '刀法讲究', '寓意', '变体与别名', '传承人确认', '备注']:
                f.write('| %s |  |\n' % k)
            f.write('\n')
    print('写入 单元档案卡.md')

    # HTML（A4 竖版，每单元一页）
    def esc(s):
        return html.escape(str(s or ''))

    def src(r):
        if not r['主式样图']:
            return ''
        rel = os.path.relpath(os.path.join(EXP, '图片', r['主式样图目录'], r['主式样图']), OUT)
        return rel.replace('\\', '/')

    parts = ["""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>乐清细纹刻纸 · 纹样单元档案卡</title>
<style>
  :root{--ink:#1c1a17;--paper:#f7f4ee;--line:#c9c0b2;--red:#C23720;--indigo:#2B5C8F;}
  *{box-sizing:border-box;}
  body{margin:0;background:#ddd;font-family:"Noto Serif SC","Source Han Serif SC","SimSun",serif;color:var(--ink);}
  .page{width:210mm;height:297mm;overflow:hidden;padding:12mm 12mm;background:var(--paper);margin:8mm auto;
        box-shadow:0 2px 12px rgba(0,0,0,.18);position:relative;display:flex;flex-direction:column;}
  .cover{justify-content:center;text-align:center;}
  .cover h1{font-size:30pt;letter-spacing:8px;margin:0 0 6mm;}
  .cover .sub{font-size:12pt;color:#5a5348;letter-spacing:2px;}
  .cover .meta{margin-top:14mm;font-size:10pt;line-height:2;color:#5a5348;}
  .cover ul{text-align:left;font-size:10.5pt;line-height:1.9;max-width:130mm;margin:10mm auto 0;}
  h2{font-size:19pt;letter-spacing:4px;margin:0;display:inline-block;}
  .no{font-family:"IBM Plex Mono",monospace;font-size:11pt;color:var(--indigo);letter-spacing:1px;}
  .hd{display:flex;align-items:baseline;gap:8mm;border-bottom:1.6pt solid var(--ink);padding-bottom:2.5mm;margin-bottom:5mm;}
  .cat{font-size:10pt;color:#5a5348;letter-spacing:2px;}
  .body{display:flex;gap:8mm;align-items:flex-start;}
  .shot{flex:0 0 70mm;}
  .shot img{width:100%;border:0.8pt solid var(--line);background:#fff;display:block;}
  .shot .cap{font-size:8pt;color:#7a7266;margin-top:2mm;line-height:1.5;}
  .data{flex:1;font-size:10.5pt;line-height:1.85;}
  .data dl{margin:0;}
  .data dt{color:#5a5348;font-size:9pt;letter-spacing:1px;margin-top:3.5mm;}
  .data dd{margin:.6mm 0 0;}
  .proj{margin-top:5mm;padding:3mm 4mm;border-left:2.5pt solid var(--red);background:rgba(194,55,32,.05);font-size:9.5pt;line-height:1.7;}
  table.q{width:100%;border-collapse:collapse;margin-top:5mm;font-size:10pt;}
  table.q th{text-align:left;font-weight:400;color:#5a5348;font-size:9pt;letter-spacing:1px;
             border-bottom:0.8pt solid var(--line);padding:2.2mm 2mm;width:32mm;}
  table.q td{border-bottom:0.6pt dashed var(--line);height:15mm;padding:1.8mm;}
  .ft{margin-top:auto;padding-top:4mm;border-top:0.6pt solid var(--line);
      font-size:8pt;color:#7a7266;display:flex;justify-content:space-between;}
  @media print{ body{background:#fff;} .page{margin:0;box-shadow:none;page-break-after:always;} }
  @page{size:A4 portrait;margin:0;}
</style></head><body>"""]

    # 封面
    parts.append('<section class="page cover">')
    parts.append('<h1>纹样单元档案卡</h1>')
    parts.append('<div class="sub">乐清细纹刻纸 · 第一阶段语法采集 · 访谈底稿</div>')
    parts.append('<div class="meta">共 %d 个单元 ｜ 源自六馆馆藏档案<br>2026-09-26</div>' % len(rows))
    parts.append('<ul>'
                 '<li>每页一个单元，左为馆藏图录里的<b>式样图</b>（原图平铺、无透视），右为档案数据。</li>'
                 '<li>下方「待确认」表由传承人填写：乐清叫法、常用圈层、常见搭配、忌讳搭配、刀法讲究、寓意。</li>'
                 '<li>带朱砂竖线的单元与项目现有 10 个单元有关，附了档案依据判定，请重点核对。</li>'
                 '<li>判定标记：✅ 有档案依据 ｜ ⚠ 口径存疑或馆藏无对应命名。</li><li>末两页 <b>P01 / P02</b> 是项目现有但馆藏查无对应命名的单元（锯齿纹、田字纹），印了项目当前画法，请传承人当面指认。</li>'
                 '</ul>')
    parts.append('</section>')

    for r in rows:
        parts.append('<section class="page">')
        parts.append('<div class="hd"><span class="no">%s</span><h2>%s</h2><span class="cat">%s</span></div>'
                     % (esc(r['编号']), esc(r['单元名']), esc(r['类别'])))
        parts.append('<div class="body">')
        s = src(r)
        if s:
            parts.append('<div class="shot"><img src="%s" alt="%s"><div class="cap">馆藏图录式样图 ｜ %s</div></div>'
                         % (esc(s), esc(r['单元名']), esc(r['主式样图'])))
        else:
            parts.append('<div class="shot" style="border:0.8pt dashed var(--line);height:60mm"></div>')
        parts.append('<div class="data"><dl>')
        parts.append('<dt>馆藏出现</dt><dd>%s 条（首选 %s ｜ 式样图 %s 张）</dd>'
                     % (esc(r['出现次数']), esc(r['首选数']), esc(r['式样图数'])))
        parts.append('<dt>代表作品</dt><dd>%s</dd>' % esc(r['代表作品'] or '—'))
        parts.append('<dt>涉及作者</dt><dd>%s</dd>' % esc(r['涉及作者'] or '—'))
        if r['常见尺寸']:
            parts.append('<dt>常见尺寸</dt><dd>%s</dd>' % esc(r['常见尺寸']))
        parts.append('<dt>全部式样图</dt><dd style="font-size:8.5pt;line-height:1.6">%s</dd>'
                     % esc(r['全部式样图'] or '—'))
        parts.append('</dl>')
        if r['项目对应单元']:
            parts.append('<div class="proj"><b>项目现有单元：%s</b><br>%s</div>'
                         % (esc(r['项目对应单元']), esc(r['项目口径判定'])))
        parts.append('</div></div>')
        parts.append('<table class="q">')
        for k in ['乐清叫法', '常用圈层', '常见搭配', '忌讳搭配', '刀法讲究', '寓意', '变体与别名', '传承人补充']:
            parts.append('<tr><th>%s</th><td></td></tr>' % esc(k))
        parts.append('</table>')
        parts.append('<div class="ft"><span>来源：样本.xlsx 六馆馆藏档案</span>'
                     '<span>传承人确认：__________</span></div>')
        parts.append('</section>')

    # 补卡：项目现有单元中馆藏无对应命名的，渲染项目当前画法供传承人对照
    PROJECT_SVG = {
        '锯齿纹': ('juchi', '-14,8 -7,-8 0,8 7,-8 14,8', 'polyline',
                   '锯齿纹 juchi ｜ 项目 bestNote：「锯齿收边，刀口最利落，老样子十有八九用它压外圈」'),
        '田字纹': ('tianzi', 'M -12 -12 H 12 V 12 H -12 Z M 0 -12 V 12 M -12 0 H 12', 'path',
                   '田字纹 tianzi ｜ 项目 DEFAULT_STATE.core 默认值，「田字打底最见功夫，细密通透，全在刀上」'),
    }
    for j, (name, (uid, d, kind, note)) in enumerate(PROJECT_SVG.items(), start=1):
        if kind == 'polyline':
            shape = '<polyline points="%s" fill="none" stroke="#1c1a17" stroke-width="0.9" stroke-linejoin="miter"/>' % d
        else:
            shape = '<path d="%s" fill="none" stroke="#1c1a17" stroke-width="0.9"/>' % d
        parts.append('<section class="page">')
        parts.append('<div class="hd"><span class="no">P%02d</span><h2>%s</h2>'
                     '<span class="cat">项目现有单元 · 待核</span></div>' % (j, esc(name)))
        parts.append('<div class="body">')
        parts.append('<div class="shot"><svg viewBox="-24 -24 48 48" style="width:100%%;background:#fff;'
                     'border:0.8pt solid var(--line);display:block">%s</svg>'
                     '<div class="cap">项目当前画法（`src/core/pattern-data.ts` 的 MOTIFS.%s）</div></div>' % (shape, uid))
        parts.append('<div class="data"><dl>')
        parts.append('<dt>馆藏出现</dt><dd><b>0 条</b> —— 1938 个馆藏作品名里无任何对应命名</dd>')
        parts.append('<dt>项目现状</dt><dd>%s</dd>' % esc(note))
        parts.append('<dt>需要确认</dt><dd>乐清有没有这个纹样？叫什么名字？用在哪个圈层？'
                     '如果没有，项目应换用馆藏里真实存在的单元。</dd>')
        parts.append('</dl>')
        parts.append('<div class="proj"><b>结论</b><br>%s</div>' % esc(PROJECT_VERDICT[name]))
        parts.append('</div></div>')
        parts.append('<table class="q">')
        for k in ['乐清叫法', '有无此纹样', '常用圈层', '常见搭配', '忌讳搭配', '刀法讲究', '寓意', '传承人补充']:
            parts.append('<tr><th>%s</th><td></td></tr>' % esc(k))
        parts.append('</table>')
        parts.append('<div class="ft"><span>对照卡：项目现有单元</span>'
                     '<span>传承人确认：__________</span></div>')
        parts.append('</section>')
    print('补充对照卡 %d 张（锯齿纹 / 田字纹）' % len(PROJECT_SVG))

    parts.append('</body></html>')
    with open(os.path.join(OUT, '单元档案卡.html'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts))
    print('写入 单元档案卡.html（%d 页 + 封面）' % len(rows))

    # 统计
    print()
    print('=== 类别分布 ===')
    for k, v in collections.Counter(r['类别'] for r in rows).most_common():
        print('  %-6s %d' % (k, v))
    print()
    print('=== 与项目现有 10 单元相关的卡（重点核对）===')
    grp = collections.defaultdict(list)
    for r in rows:
        if r['项目对应单元']:
            grp[r['项目对应单元']].append(r)
    for pu in ['正字纹', '人字纹', '工字纹', '月牙纹', '波浪纹', '龟背纹', '鱼鳞纹', '菊花纹']:
        g = grp.get(pu, [])
        print('  %-6s ← %s' % (pu, '、'.join('%s(%s)' % (r['单元名'], r['编号']) for r in g) or '无'))
    print()
    print('=== 项目单元中在馆藏无对应命名的（须重点核实）===')
    for pu in ['锯齿纹', '田字纹']:
        print('  %-6s %s' % (pu, PROJECT_VERDICT[pu]))


if __name__ == '__main__':
    main()
