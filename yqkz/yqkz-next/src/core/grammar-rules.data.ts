/* ================================================================
   语法规则表（数据驱动）
   传承人访谈后只需修改本文件——录入规则就是填表，不用写代码。
   note 中可用占位符：{unit} 纹样名、{slot} 圈层名
   ================================================================ */

import type { SlotId, UnitKind } from './pattern-data'

export type VerdictLevel = 'classic' | 'rare' | 'avoid'

/** 规则表版本：UI 文案与样本标注（GrammarAnnotation.version）共用此常量，
    规则表每次增删改必须递增——旧样本按它区分口径 */
export const RULES_VERSION = '0.2'

/** 单元 × 圈层规则：匹配越具体优先级越高（unit > kind > 兜底） */
export interface SlotRule {
  when: {
    unit?: string
    kind?: UnitKind
    slot: SlotId | 'any'
  }
  level: VerdictLevel
  note: string
}

/** 搭配规则：a、b 同框即触发；a === b 表示同一单元出现两次以上 */
export interface PairRule {
  a: string
  b: string
  level: VerdictLevel
  note: string
}

/** 整体规则 */
export interface GlobalRule {
  id: 'all-same'
  level: VerdictLevel
  note: string
}

/* ── 单元 × 圈层（不在 best 位置时的评语）── */
export const SLOT_RULES: SlotRule[] = [
  { when: { unit: 'juchi', slot: 'core' }, level: 'avoid', note: '锯齿填心太闹，中间透不过气，老艺人不这么干。' },
  { when: { unit: 'juhua', slot: 'frame' }, level: 'rare', note: '花开在边上，主次就颠倒了。' },
  { when: { unit: 'juhua', slot: 'mid' }, level: 'rare', note: '花开在边上，主次就颠倒了。' },
  { when: { unit: 'yueya', slot: 'frame' }, level: 'rare', note: '月牙压边少见，弧线太软，撑不起边框。' },
  { when: { kind: 'field', slot: 'frame' }, level: 'rare', note: '拿底纹当{slot}，不是不行，是少了层次。' },
  { when: { kind: 'field', slot: 'mid' }, level: 'rare', note: '拿底纹当{slot}，不是不行，是少了层次。' },
  { when: { kind: 'band', slot: 'core' }, level: 'rare', note: '骨架纹样填心显得空，中间该是细底加一朵花。' },
  // 兜底：不在 best 位置且未命中上面任何一条
  { when: { slot: 'any' }, level: 'rare', note: '{unit}放在{slot}用得不多，不算错，但少见。' },
]

/* ── 搭配规则 ── */
export const PAIR_RULES: PairRule[] = [
  { a: 'zhengzi', b: 'yueya', level: 'classic', note: '正字配月牙，一刚一柔，传了几辈子的经典搭配。' },
  { a: 'yueya', b: 'juhua', level: 'classic', note: '月牙托菊，花好月圆，婚嫁样子里常见。' },
  { a: 'bolang', b: 'yulin', level: 'rare', note: '水波配鱼鳞，渔家题材才这么用，有出处。' },
  { a: 'renzi', b: 'gongzi', level: 'rare', note: '人字配工字，是织锦的排布，刻纸里偶尔借来。' },
  { a: 'juchi', b: 'juchi', level: 'avoid', note: '两层锯齿挨着，密得扎眼，行话叫"打架"。' },
  { a: 'tianzi', b: 'guibei', level: 'avoid', note: '两块底子叠在一起，分不出主次了。' },
]

/* ── 整体规则 ── */
export const GLOBAL_RULES: GlobalRule[] = [
  { id: 'all-same', level: 'avoid', note: '三个圈用同一种纹，行话叫偷懒，不叫统一。' },
]
