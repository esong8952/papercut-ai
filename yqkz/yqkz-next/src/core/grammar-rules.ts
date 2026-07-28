/* ================================================================
   语法评判引擎（纯函数）：LabState → 评语数组
   规则内容全部来自 grammar-rules.data.ts，本文件只负责匹配逻辑
   ================================================================ */

import type { LabState, SlotId } from './pattern-data'
import { SLOT_NAMES, unitById } from './pattern-data'
import type { VerdictLevel } from './grammar-rules.data'
import { GLOBAL_RULES, PAIR_RULES, SLOT_RULES } from './grammar-rules.data'

export interface Verdict {
  level: VerdictLevel
  text: string
  /** 触发来源，写入语法标注供训练/研究溯源 */
  source: 'global' | 'slot' | 'pair'
  /** 涉及的圈层（违例圈注等可视化用） */
  slots?: SlotId[]
}

const SLOTS: SlotId[] = ['frame', 'mid', 'core']

function fill(note: string, unitName: string, slotName: string): string {
  return note.replace('{unit}', unitName).replace('{slot}', slotName)
}

export function evaluateGrammar(state: LabState): Verdict[] {
  const verdicts: Verdict[] = []

  // 整体规则
  if (state.frame === state.mid && state.mid === state.core) {
    const g = GLOBAL_RULES.find((r) => r.id === 'all-same')
    if (g) verdicts.push({ level: g.level, text: g.note, source: 'global', slots: [...SLOTS] })
  }

  // 单元 × 圈层规则
  for (const slot of SLOTS) {
    const unit = unitById(state[slot])
    if (unit.best.includes(slot)) {
      verdicts.push({ level: 'classic', text: unit.bestNote, source: 'slot', slots: [slot] })
      continue
    }
    // 优先级：unit 精确匹配 > kind 匹配 > 兜底
    const rule =
      SLOT_RULES.find((r) => r.when.unit === unit.id && r.when.slot === slot) ??
      SLOT_RULES.find((r) => !r.when.unit && r.when.kind === unit.kind && r.when.slot === slot) ??
      SLOT_RULES.find((r) => !r.when.unit && !r.when.kind && r.when.slot === 'any')
    if (rule) {
      verdicts.push({
        level: rule.level,
        text: fill(rule.note, unit.name, SLOT_NAMES[slot]),
        source: 'slot',
        slots: [slot],
      })
    }
  }

  // 搭配规则
  const ids = [state.frame, state.mid, state.core]
  for (const pr of PAIR_RULES) {
    const hitSlots = SLOTS.filter((s) => state[s] === pr.a || state[s] === pr.b)
    if (pr.a === pr.b) {
      if (ids.filter((x) => x === pr.a).length >= 2) {
        verdicts.push({ level: pr.level, text: pr.note, source: 'pair', slots: hitSlots })
      }
    } else if (ids.includes(pr.a) && ids.includes(pr.b)) {
      verdicts.push({ level: pr.level, text: pr.note, source: 'pair', slots: hitSlots })
    }
  }

  return verdicts.slice(0, 6)
}
