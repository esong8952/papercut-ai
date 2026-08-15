/* ================================================================
   纹样单元数据层 —— 从《纹样语法实验室》概念原型移植
   第一阶段语法采集完成后，本文件将替换为传承人确认的真实数据
   ================================================================ */

export type SlotId = 'frame' | 'mid' | 'core'
export type UnitKind = 'band' | 'field' | 'motif'
export type MotifSeg =
  | { t: 'd'; d: string }
  | { t: 'poly'; pts: number[][]; closed?: boolean }
  | { t: 'petal'; a: number }

export interface PatternUnit {
  id: string
  name: string
  alias: string
  meaning: string
  kind: UnitKind
  /** 该纹样最适合的圈层 */
  best: SlotId[]
  /** 用在最佳圈层时的老艺人评语 */
  bestNote: string
}

export interface LabState {
  frame: string
  mid: string
  core: string
}

/* ── 几何工具（纯函数）── */

export function polarPt(cx: number, cy: number, r: number, aDeg: number): [number, number] {
  const t = ((aDeg - 90) * Math.PI) / 180
  return [cx + r * Math.cos(t), cy + r * Math.sin(t)]
}

export function circleD(cx: number, cy: number, r: number): string {
  return `M ${cx + r} ${cy} A ${r} ${r} 0 1 1 ${cx - r} ${cy} A ${r} ${r} 0 1 1 ${cx + r} ${cy}`
}

export function gcd(a: number, b: number): number {
  return b ? gcd(b, a % b) : a
}

/** 花瓣局部路径（沿 -Y 方向） */
export function petalPathLocal(): string {
  return 'M 0 -3 Q 5.5 -9 0 -16 Q -5.5 -9 0 -3 Z'
}

function hexPts(r: number): number[][] {
  const pts: number[][] = []
  for (let i = 0; i < 6; i++) {
    const a = (Math.PI / 180) * (60 * i + 30)
    pts.push([r * Math.cos(a), r * Math.sin(a)])
  }
  return pts
}

/* ── 纹样单元定义（局部坐标，约 -16 ~ 16）── */

export const MOTIFS: Record<string, MotifSeg[]> = {
  zhengzi: [{ t: 'poly', pts: [[-14, -14], [14, -14], [14, 14], [-14, 14], [-14, -5], [5, -5], [5, 5], [-4, 5]] }],
  renzi: [
    { t: 'poly', pts: [[-13, 12], [0, -2], [13, 12]] },
    { t: 'poly', pts: [[-8, 12], [0, 3.5], [8, 12]] },
    { t: 'poly', pts: [[-3.5, 12], [0, 8.5], [3.5, 12]] },
  ],
  gongzi: [
    { t: 'poly', pts: [[-12, -12], [12, -12]] },
    { t: 'poly', pts: [[0, -12], [0, 12]] },
    { t: 'poly', pts: [[-12, 12], [12, 12]] },
  ],
  juchi: [{ t: 'poly', pts: [[-14, 8], [-7, -8], [0, 8], [7, -8], [14, 8]] }],
  yueya: [{ t: 'd', d: 'M -13 4 A 13 13 0 0 1 13 4 A 26 26 0 0 0 -13 4 Z' }],
  tianzi: [{ t: 'd', d: 'M -12 -12 H 12 V 12 H -12 Z M 0 -12 V 12 M -12 0 H 12' }],
  guibei: [{ t: 'poly', pts: hexPts(13), closed: true }],
  yulin: [{ t: 'd', d: 'M -8 -4 A 8 8 0 0 1 8 -4 M -16 6 A 8 8 0 0 1 0 6 M 0 6 A 8 8 0 0 1 16 6 M -8 16 A 8 8 0 0 1 8 16' }],
  bolang: [{ t: 'd', d: 'M -18 0 Q -12 -9 -6 0 T 6 0 T 18 0' }],
  juhua: [
    ...[0, 45, 90, 135, 180, 225, 270, 315].map((a) => ({ t: 'petal' as const, a })),
    { t: 'd', d: circleD(0, 0, 3.5) },
  ],
}

export const UNITS: PatternUnit[] = [
  { id: 'zhengzi', name: '正字纹', alias: 'Fret',     meaning: '富贵绵延 · 万字不断头', kind: 'band',  best: ['frame', 'mid'], bestNote: '正字压边，富贵不断头，撑得住整幅的场面。' },
  { id: 'juchi',   name: '锯齿纹', alias: 'Sawtooth', meaning: '锋芒收边 · 驱邪纳吉',   kind: 'band',  best: ['frame'],        bestNote: '锯齿收边，刀口最利落，老样子十有八九用它压外圈。' },
  { id: 'renzi',   name: '人字纹', alias: 'Chevron',  meaning: '人丁兴旺 · 相互扶持',   kind: 'band',  best: ['mid', 'frame'], bestNote: '人字层层相叠，放在中圈，有互相扶持的意思。' },
  { id: 'gongzi',  name: '工字纹', alias: 'Gong',     meaning: '规矩方正 · 顶天立地',   kind: 'band',  best: ['mid', 'frame'], bestNote: '工字方正，横竖都立得住，中圈外圈都压得住。' },
  { id: 'yueya',   name: '月牙纹', alias: 'Crescent', meaning: '阴柔圆满 · 花好月圆',   kind: 'band',  best: ['mid'],          bestNote: '月牙抱心，一道弧线弯过来，整幅就活了。' },
  { id: 'bolang',  name: '波浪纹', alias: 'Wave',     meaning: '源远流长 · 生生不息',   kind: 'band',  best: ['mid', 'frame'], bestNote: '水波流转，中圈用它，整幅都有生气。' },
  { id: 'tianzi',  name: '田字纹', alias: 'Field',    meaning: '田畴丰稔 · 四方安稳',   kind: 'field', best: ['core'],         bestNote: '田字打底最见功夫，细密通透，全在刀上。' },
  { id: 'guibei',  name: '龟背纹', alias: 'Hex',      meaning: '长寿安康 · 龟龄鹤寿',   kind: 'field', best: ['core'],         bestNote: '龟背延年，底子稳，寓意也稳。' },
  { id: 'yulin',   name: '鱼鳞纹', alias: 'Scale',    meaning: '连年有余 · 如鱼得水',   kind: 'field', best: ['core'],         bestNote: '鱼鳞细底，密而不乱，是手上功夫。' },
  { id: 'juhua',   name: '菊花纹', alias: 'Mum',      meaning: '傲霜高洁 · 益寿延年',   kind: 'motif', best: ['core'],         bestNote: '心上一朵花，四面来朝，最正统的团花格局。' },
]

export const unitById = (id: string): PatternUnit => {
  const u = UNITS.find((x) => x.id === id)
  if (!u) throw new Error(`Unknown pattern unit: ${id}`)
  return u
}

/** 经典组合（传承人认可的老样子），随机灵感与 mock 生成共用 */
export const CLASSICS: [string, string, string][] = [
  ['juchi', 'yueya', 'tianzi'],
  ['zhengzi', 'yueya', 'guibei'],
  ['zhengzi', 'yueya', 'tianzi'],
  ['juchi', 'bolang', 'yulin'],
  ['zhengzi', 'gongzi', 'juhua'],
  ['renzi', 'yueya', 'tianzi'],
  ['juchi', 'renzi', 'juhua'],
  ['juchi', 'yueya', 'guibei'],
]

export const DEFAULT_STATE: LabState = { frame: 'juchi', mid: 'yueya', core: 'tianzi' }

/** URL query → 合法 LabState；任一非法值只回落该圈层，防手输坏链接白屏。
 *  掃码落地页（/hand 与 /ar）共用，保证两处参数口径一致 */
export function stateFromQuery(q: Record<string, unknown>): LabState {
  const pick = (v: unknown, fallback: string) =>
    typeof v === 'string' && UNITS.some((u) => u.id === v) ? v : fallback
  return {
    frame: pick(q.f, DEFAULT_STATE.frame),
    mid: pick(q.m, DEFAULT_STATE.mid),
    core: pick(q.c, DEFAULT_STATE.core),
  }
}

export const SLOT_NAMES: Record<SlotId, string> = { frame: '外框', mid: '中圈', core: '主体' }
