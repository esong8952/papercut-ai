/* ================================================================
   纹样渲染器（纯函数）：LabState → SVG 路径描述数组
   与 Vue / DOM 解耦，组件负责把 PathSpec 渲染为 <path>
   ================================================================ */

import type { LabState, MotifSeg, PatternUnit } from './pattern-data'
import { MOTIFS, circleD, gcd, petalPathLocal, polarPt, unitById } from './pattern-data'

/** 三才式圈层标识（外框 / 中圈 / 主体） */
export type LayerId = 'frame' | 'mid' | 'core'

export interface PathSpec {
  d: string
  sw: number
  transform?: string
  /** 是否放入中心圆形裁剪区（底纹用） */
  clipped?: boolean
  /** 所属圈层，供刻线动画按 data-layer 分组 */
  layer?: LayerId
}

export interface RenderResult {
  paths: PathSpec[]
  /** 估算刀数 */
  cuts: number
  /** 整齐对称重数（gcd），1 表示非整齐 */
  symmetry: number
  /** 画布尺寸（viewBox 为 0 0 size size） */
  size: number
  /** 中心 */
  center: number
  /** 底纹裁剪半径 */
  clipRadius: number
}

const SIZE = 480
const PC = 240
const CLIP_R = 146

/* ── 单元缩略图（纹样库 tile 用，局部 viewBox -20 -20 40 40）── */

export function motifTileSpecs(unitId: string): PathSpec[] {
  const segs = MOTIFS[unitId] ?? []
  return segs.map((seg) => segToSpec(seg, 1.7))
}

function segToSpec(seg: MotifSeg, sw: number, transform?: string): PathSpec {
  if (seg.t === 'd') return { d: seg.d, sw, transform }
  if (seg.t === 'poly')
    return { d: 'M ' + seg.pts.map((p) => p.join(' ')).join(' L ') + (seg.closed ? ' Z' : ''), sw, transform }
  // petal
  const rot = transform ? `${transform} rotate(${seg.a})` : `rotate(${seg.a})`
  return { d: petalPathLocal(), sw, transform: rot }
}

/* ── 环带 / 底纹 / 花心 几何生成 ── */

function zigzagRingD(r1: number, r2: number, n: number): string {
  let d = ''
  for (let i = 0; i <= n * 2; i++) {
    const a = (i * 360) / (n * 2)
    const r = i % 2 ? r2 : r1
    const [x, y] = polarPt(PC, PC, r, a)
    d += (i === 0 ? 'M ' : 'L ') + x + ' ' + y + ' '
  }
  return d + 'Z'
}

function waveRingD(rm: number, amp: number, freq: number): string {
  let d = ''
  for (let a = 0; a <= 360; a += 2) {
    const rr = rm + amp * Math.sin(((a * Math.PI) / 180) * freq)
    const [x, y] = polarPt(PC, PC, rr, a)
    d += (a === 0 ? 'M ' : 'L ') + x + ' ' + y + ' '
  }
  return d + 'Z'
}

function gridD(sp: number, out: { cuts: number }): string {
  const S = 142
  let d = ''
  for (let k = -Math.ceil(S / sp); k <= Math.ceil(S / sp); k++) {
    const o = k * sp
    d += `M ${PC + o} ${PC - S} L ${PC + o} ${PC + S} M ${PC - S} ${PC + o} L ${PC + S} ${PC + o} `
    out.cuts += 2
  }
  return d
}

function hexD(x: number, y: number, r: number): string {
  const pts: string[] = []
  for (let i = 0; i < 6; i++) {
    const a = (Math.PI / 180) * (60 * i + 30)
    pts.push((x + r * Math.cos(a)).toFixed(1) + ' ' + (y + r * Math.sin(a)).toFixed(1))
  }
  return 'M ' + pts.join(' L ') + ' Z '
}

function petalAt(a: number, r0: number, r1: number, spread: number): string {
  const b = polarPt(PC, PC, r0, a)
  const t = polarPt(PC, PC, r1, a)
  const rm = (r0 + r1) / 2 + 8
  const lc = polarPt(PC, PC, rm, a - spread)
  const rc = polarPt(PC, PC, rm, a + spread)
  return `M ${b[0]} ${b[1]} Q ${lc[0]} ${lc[1]} ${t[0]} ${t[1]} Q ${rc[0]} ${rc[1]} ${b[0]} ${b[1]} Z`
}

/* ── 三段绘制 ── */

interface Ctx {
  paths: PathSpec[]
  cuts: number
  /** 当前绘制圈层，add / drawBand 写入 PathSpec.layer */
  layer?: LayerId
}

function add(ctx: Ctx, d: string, sw: number, transform?: string, clipped?: boolean): void {
  ctx.paths.push({ d, sw, transform, clipped, layer: ctx.layer })
  ctx.cuts++
}

/** 环带：返回单元重复数（用于对称计算） */
function drawBand(ctx: Ctx, unit: PatternUnit, r1: number, r2: number): number {
  const rm = (r1 + r2) / 2
  add(ctx, circleD(PC, PC, r2), 0.9)
  add(ctx, circleD(PC, PC, r1), 0.9)
  if (unit.id === 'juchi') {
    const n = Math.round((rm * Math.PI * 2) / 28)
    add(ctx, zigzagRingD(r1 + 2, r2 - 2, n), 1.1)
    ctx.cuts += n - 1
    return n
  }
  if (unit.id === 'bolang') {
    const n = Math.round((2 * Math.PI * rm) / 56)
    add(ctx, waveRingD(rm, (r2 - r1) / 2 - 2, n), 1.1)
    ctx.cuts += n - 1
    return n
  }
  const spacing = unit.kind === 'motif' ? 72 : 46
  const n = Math.round((2 * Math.PI * rm) / spacing)
  const s = (r2 - r1) / 34
  for (const seg of MOTIFS[unit.id]) {
    for (let i = 0; i < n; i++) {
      const a = (i * 360) / n
      const [x, y] = polarPt(PC, PC, rm, a)
      ctx.paths.push({ ...segToSpec(seg, 1.1, `translate(${x} ${y}) rotate(${a}) scale(${s})`), layer: ctx.layer })
      ctx.cuts++
    }
  }
  return n
}

/** 中心底纹（clipped 部分由组件放入 clipPath 组） */
function drawField(ctx: Ctx, unit: PatternUnit): void {
  add(ctx, circleD(PC, PC, CLIP_R), 0.9)
  add(ctx, circleD(PC, PC, 138), 0.7)
  const counter = { cuts: 0 }
  if (unit.id === 'tianzi') {
    add(ctx, gridD(15, counter), 0.7, undefined, true)
  } else if (unit.id === 'guibei') {
    let d = ''
    const r = 15
    const dx = Math.sqrt(3) * r
    const dy = 1.5 * r
    const R = 140
    for (let row = -Math.ceil(R / dy); row <= Math.ceil(R / dy); row++) {
      for (let col = -Math.ceil(R / dx); col <= Math.ceil(R / dx); col++) {
        const x = PC + col * dx + (row % 2 ? dx / 2 : 0)
        const y = PC + row * dy
        if (Math.hypot(x - PC, y - PC) > R + r) continue
        d += hexD(x, y, r)
        counter.cuts++
      }
    }
    add(ctx, d, 0.7, undefined, true)
  } else if (unit.id === 'yulin') {
    let d = ''
    const r = 11
    const R = 140
    let row = 0
    for (let y = PC - R; y <= PC + R; y += r * 1.15, row++) {
      const off = row % 2 ? r : 0
      for (let x = PC - R - off; x <= PC + R; x += 2 * r) {
        if (Math.hypot(x + r - PC, y - PC) > R) continue
        d += `M ${x} ${y} A ${r} ${r} 0 0 1 ${x + 2 * r} ${y} `
        counter.cuts++
      }
    }
    add(ctx, d, 0.7, undefined, true)
  } else {
    // 非底纹类单元填心时：退化为斜格底
    add(ctx, gridD(10, counter), 0.7, `rotate(45 ${PC} ${PC})`, true)
  }
  ctx.cuts += counter.cuts - 1
}

/** 中央花朵：返回花瓣数 */
function drawFlower(ctx: Ctx, isJuhua: boolean): number {
  const n = isJuhua ? 12 : 8
  for (let i = 0; i < n; i++) add(ctx, petalAt((i * 360) / n, 38, isJuhua ? 128 : 112, 15), 1.3)
  for (let i = 0; i < n; i++) add(ctx, petalAt((i * 360) / n + 180 / n, 34, 76, 12), 1.1)
  add(ctx, circleD(PC, PC, 24), 1.4)
  add(ctx, circleD(PC, PC, 16), 1)
  add(ctx, 'M -7 -7 L 7 -7 L 7 7 L -7 7 L -7 -2.5 L 2.5 -2.5 L 2.5 2.5 L -2 2.5', 1, `translate(${PC} ${PC}) scale(0.9)`)
  return n
}

/* ── 主入口 ── */

export function renderPattern(state: LabState): RenderResult {
  const ctx: Ctx = { paths: [], cuts: 0 }

  // 外圈装裱双线（归外框圈层）
  ctx.layer = 'frame'
  add(ctx, circleD(PC, PC, 234), 1.6)
  add(ctx, circleD(PC, PC, 228), 1)

  const fu = unitById(state.frame)
  const mu = unitById(state.mid)
  const cu = unitById(state.core)

  const nFrame = drawBand(ctx, fu, 205, 225)
  ctx.layer = 'mid'
  const nMid = drawBand(ctx, mu, 162, 186)
  ctx.layer = 'core'
  drawField(ctx, cu)
  const nPetal = drawFlower(ctx, cu.id === 'juhua')

  const symmetry = gcd(gcd(nFrame, nMid), nPetal)

  return {
    paths: ctx.paths,
    cuts: ctx.cuts,
    symmetry,
    size: SIZE,
    center: PC,
    clipRadius: CLIP_R,
  }
}

/** 把渲染结果序列化为独立 SVG 字符串（导出 / mock 生成共用） */
export function toSvgString(result: RenderResult, desc?: string): string {
  const { size, center, clipRadius } = result
  const open = result.paths.filter((p) => !p.clipped)
  const clipped = result.paths.filter((p) => p.clipped)
  const pathEl = (p: PathSpec) =>
    `<path d="${p.d}" stroke-width="${p.sw}"${p.transform ? ` transform="${p.transform}"` : ''}/>`
  // 按圈层输出 <g data-layer>，供刻线动画分组；无 layer 标记的路径原样保留在组外
  const layerGroup = (layer: LayerId) => {
    const inner = open.filter((p) => p.layer === layer).map(pathEl).join('')
    const clipInner = layer === 'core' && clipped.length
      ? `<g clip-path="url(#fclip)">${clipped.map(pathEl).join('')}</g>`
      : ''
    return `<g data-layer="${layer}">${inner}${clipInner}</g>`
  }
  return [
    '<?xml version="1.0" encoding="UTF-8"?>',
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}">`,
    desc ? `<desc>${desc}</desc>` : '',
    `<clipPath id="fclip"><circle cx="${center}" cy="${center}" r="${clipRadius}"/></clipPath>`,
    '<g fill="none" stroke="#161511" stroke-linecap="round" stroke-linejoin="round">',
    open.filter((p) => !p.layer).map(pathEl).join(''),
    layerGroup('frame'),
    layerGroup('mid'),
    layerGroup('core'),
    '</g></svg>',
  ].join('')
}
