/* 语法评判引擎用例：匹配优先级 / 三级判定 / 搭配与整体规则 / 评语上限 */

import { describe, expect, it } from 'vitest'
import type { LabState } from './pattern-data'
import { CLASSICS, DEFAULT_STATE } from './pattern-data'
import { evaluateGrammar } from './grammar-rules'
import { buildAnnotation } from './grammar-export'
import { RULES_VERSION } from './grammar-rules.data'

describe('evaluateGrammar 匹配优先级（unit 精确 > kind > 兜底）', () => {
  it('unit 精确匹配：锯齿填主体 → avoid 级"锯齿填心"', () => {
    const state: LabState = { frame: 'zhengzi', mid: 'yueya', core: 'juchi' }
    const hit = evaluateGrammar(state).find((v) => v.source === 'slot' && v.slots?.includes('core'))
    expect(hit?.level).toBe('avoid')
    expect(hit?.text).toContain('锯齿填心')
  })

  it('kind 匹配：band 类填主体（无 unit 精确规则时）→"骨架纹样填心"', () => {
    const state: LabState = { frame: 'zhengzi', mid: 'yueya', core: 'bolang' }
    const hit = evaluateGrammar(state).find((v) => v.source === 'slot' && v.slots?.includes('core'))
    expect(hit?.level).toBe('rare')
    expect(hit?.text).toContain('骨架纹样填心')
  })

  it('兜底规则：锯齿放中圈（best 外、无 unit/kind 规则）→ 占位符注入圈层名', () => {
    const state: LabState = { frame: 'zhengzi', mid: 'juchi', core: 'tianzi' }
    const hit = evaluateGrammar(state).find((v) => v.source === 'slot' && v.slots?.includes('mid'))
    expect(hit?.level).toBe('rare')
    expect(hit?.text).toContain('锯齿纹')
    expect(hit?.text).toContain('中圈')
    expect(hit?.text).not.toMatch(/\{unit\}|\{slot\}/)
  })
})

describe('evaluateGrammar 判定与来源', () => {
  it('best 位置的单元得 classic，且来源标记为 slot', () => {
    const verdicts = evaluateGrammar(DEFAULT_STATE)
    const slotVerdicts = verdicts.filter((v) => v.source === 'slot')
    expect(slotVerdicts.length).toBe(3)
    for (const v of slotVerdicts) expect(v.level).toBe('classic')
  })

  it('level 只会是三级之一（classic / rare / avoid）', () => {
    for (const state of [
      DEFAULT_STATE,
      { frame: 'juchi', mid: 'juchi', core: 'juchi' },
      { frame: 'tianzi', mid: 'guibei', core: 'juhua' },
    ]) {
      for (const v of evaluateGrammar(state)) {
        expect(['classic', 'rare', 'avoid']).toContain(v.level)
      }
    }
  })

  it('搭配规则 a===b：同单元出现两次触发 juchi 打架，且圈层定位到两处', () => {
    const state: LabState = { frame: 'juchi', mid: 'juchi', core: 'tianzi' }
    const hit = evaluateGrammar(state).find((v) => v.source === 'pair')
    expect(hit?.level).toBe('avoid')
    expect(hit?.text).toContain('打架')
    expect(hit?.slots).toContain('frame')
    expect(hit?.slots).toContain('mid')
  })

  it('整体规则：三个圈同纹触发 all-same', () => {
    const state: LabState = { frame: 'renzi', mid: 'renzi', core: 'renzi' }
    const hit = evaluateGrammar(state).find((v) => v.source === 'global')
    expect(hit?.level).toBe('avoid')
  })

  it('评语上限 6 条（引擎内截断）', () => {
    const state: LabState = { frame: 'juchi', mid: 'juchi', core: 'juchi' }
    expect(evaluateGrammar(state).length).toBeLessThanOrEqual(6)
  })
})

describe('CLASSICS × 规则表一致性（数据资产最重要的不变量）', () => {
  it('每条经典组合（传承人认可的老样子）都不得触发 avoid 级评语', () => {
    for (const [f, m, c] of CLASSICS) {
      const avoids = evaluateGrammar({ frame: f, mid: m, core: c }).filter((v) => v.level === 'avoid')
    expect(avoids, `经典组合 ${f}/${m}/${c} 不应违规`).toHaveLength(0)
    }
  })
})

describe('样本标注版本口径', () => {
  it('GrammarAnnotation 带 schemaVersion 与规则表版本，版本升级后旧样本可区分', () => {
    const anno = buildAnnotation(
      DEFAULT_STATE,
      evaluateGrammar(DEFAULT_STATE),
      // 任意合法渲染结果即可，版本断言不依赖几何
      { paths: [], cuts: 1, symmetry: 1, size: 480, center: 240, clipRadius: 146 },
      1,
    )
    expect(anno.schemaVersion).toBe(1)
    expect(anno.version).toBe(RULES_VERSION)
  })
})
