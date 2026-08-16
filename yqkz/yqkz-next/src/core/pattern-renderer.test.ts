/* 渲染器用例：确定性（明信片/AR 逐像素同源的前提）/ 圈层标记 / 量化指标 */

import { describe, expect, it } from 'vitest'
import type { LabState } from './pattern-data'
import { CLASSICS, DEFAULT_STATE, MOTIFS, UNITS } from './pattern-data'
import { motifTileSpecs, renderPattern, toSvgString } from './pattern-renderer'

describe('renderPattern 确定性', () => {
  it('同一 state 两次渲染深度相等（对象级）', () => {
    expect(renderPattern(DEFAULT_STATE)).toEqual(renderPattern(DEFAULT_STATE))
  })

  it('同一 state 的 SVG 序列化逐字符一致 —— 明信片与 AR 追踪目标同源的前提', () => {
    const a = toSvgString(renderPattern(DEFAULT_STATE))
    const b = toSvgString(renderPattern(DEFAULT_STATE))
    expect(a).toBe(b)
  })
})

describe('renderPattern 结构与量化指标', () => {
  it('默认组合（锯齿外框/月牙中圈/田字主体）对称重数为 8 轴', () => {
    // nFrame=48（锯齿外圈）、nMid=24（月牙中圈）、花瓣 8：gcd(48,24,8)=8。
    // 几何参数（环带半径/间距）调整时需同步更新期望值。
    const r = renderPattern(DEFAULT_STATE)
    expect(r.symmetry).toBe(8)
    expect(r.cuts).toBeGreaterThan(0)
    expect(r.paths.length).toBeGreaterThan(0)
  })

  it('非整齐组合对称重数至少为 1（gcd 兜底）', () => {
    const state: LabState = { frame: 'renzi', mid: 'gongzi', core: 'juhua' }
    expect(renderPattern(state).symmetry).toBeGreaterThanOrEqual(1)
  })

  it('路径带齐三圈层标记（供刻线动画分组）', () => {
    const layers = new Set(
      renderPattern(DEFAULT_STATE).paths.filter((p) => p.layer).map((p) => p.layer),
    )
    expect(layers).toEqual(new Set(['frame', 'mid', 'core']))
  })

  it('全部经典组合都能渲染出非空路径', () => {
    for (const [f, m, c] of CLASSICS) {
      const r = renderPattern({ frame: f, mid: m, core: c })
      expect(r.paths.length).toBeGreaterThan(0)
      expect(r.cuts).toBeGreaterThan(0)
    }
  })

  it('toSvgString 输出三个 data-layer 分组与裁剪定义', () => {
    const svg = toSvgString(renderPattern(DEFAULT_STATE))
    expect(svg).toContain('<g data-layer="frame">')
    expect(svg).toContain('<g data-layer="mid">')
    expect(svg).toContain('<g data-layer="core">')
    expect(svg).toContain('<clipPath id="fclip">')
  })

  it('十个单元的缩略图 specs 均非空（纹样库 tile 依赖）', () => {
    for (const u of UNITS) {
      expect(motifTileSpecs(u.id).length).toBeGreaterThan(0)
    }
    // 渲染与缩略图共用 MOTIFS，锁死数据完整性：每个单元都有几何定义
    for (const u of UNITS) expect(MOTIFS[u.id]).toBeTruthy()
  })
})
