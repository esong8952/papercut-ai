/* 数据层用例：URL 参数白名单校验 / 单元库与经典组合完整性 */

import { describe, expect, it } from 'vitest'
import { CLASSICS, DEFAULT_STATE, UNITS, stateFromQuery, unitById } from './pattern-data'

describe('stateFromQuery 白名单校验（扫码落地页 /hand、/ar 共用）', () => {
  it('合法 id 原样保留', () => {
    expect(stateFromQuery({ f: 'zhengzi', m: 'yueya', c: 'juhua' })).toEqual({
      frame: 'zhengzi',
      mid: 'yueya',
      core: 'juhua',
    })
  })

  it('未知字符串、数字、缺失值各自回落默认圈层，不抛错（防手输坏链白屏）', () => {
    expect(stateFromQuery({ f: 'hacker', m: 'yueya', c: 42 })).toEqual({
      frame: DEFAULT_STATE.frame,
      mid: 'yueya',
      core: DEFAULT_STATE.core,
    })
    expect(stateFromQuery({})).toEqual(DEFAULT_STATE)
  })
})

describe('单元库与经典组合完整性', () => {
  it('单元 id 唯一', () => {
    const ids = UNITS.map((u) => u.id)
    expect(new Set(ids).size).toBe(ids.length)
  })

  it('unitById 未知 id 抛错（调用方 bug 早暴露）', () => {
    expect(() => unitById('nonexistent')).toThrow()
  })

  it('每条经典组合的三个 id 都在单元库内（随机灵感与 mock 生成依赖）', () => {
    const ids = new Set(UNITS.map((u) => u.id))
    for (const combo of CLASSICS) {
      for (const id of combo) expect(ids.has(id)).toBe(true)
    }
  })
})
