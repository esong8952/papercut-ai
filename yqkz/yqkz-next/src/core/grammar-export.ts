/* ================================================================
   语法标注导出：LabState + 评语 → 结构化 JSON / SVG / LoRA caption
   三方共用同一份 schema：前端导出、训练标签、传承人评判记录
   ================================================================ */

import type { LabState } from './pattern-data'
import { unitById } from './pattern-data'
import type { Verdict } from './grammar-rules'
import { RULES_VERSION } from './grammar-rules.data'
import type { RenderResult } from './pattern-renderer'
import { toSvgString } from './pattern-renderer'

export interface GrammarAnnotation {
  id: string
  /** 导出结构本身的版本（结构变更时递增），区别于规则表版本 */
  schemaVersion: number
  /** 评判时所用规则表版本（RULES_VERSION），规则升级后旧样本按它区分口径 */
  version: string
  createdAt: string
  composition: 'sancai-tuanhua' // 三才式团花（当前唯一构图，后续扩展）
  frame: string
  mid: string
  core: string
  symmetry: number
  cuts: number
  verdicts: { level: string; note: string; source: string }[]
  /** kohya_ss 训练用 caption（触发词 + 语法标签） */
  caption: string
}

const pad4 = (n: number) => String(n).padStart(4, '0')

export function buildAnnotation(
  state: LabState,
  verdicts: Verdict[],
  render: RenderResult,
  sampleCount: number,
): GrammarAnnotation {
  const caption = [
    'yueqing_xwkz',
    `frame:${state.frame}`,
    `band:${state.mid}`,
    `core:${state.core}`,
    `sym:${render.symmetry}axis`,
    verdicts.some((v) => v.level === 'avoid') ? 'grammar:violation' : 'grammar:valid',
  ].join(', ')

  return {
    id: `GRAMMAR-${pad4(sampleCount)}`,
    schemaVersion: 1,
    version: RULES_VERSION,
    createdAt: new Date().toISOString(),
    composition: 'sancai-tuanhua',
    frame: state.frame,
    mid: state.mid,
    core: state.core,
    symmetry: render.symmetry,
    cuts: render.cuts,
    verdicts: verdicts.map((v) => ({ level: v.level, note: v.text, source: v.source })),
    caption,
  }
}

export function annotationFileName(state: LabState, ext: 'json' | 'svg' | 'png'): string {
  const f = unitById(state.frame).name
  const m = unitById(state.mid).name
  const c = unitById(state.core).name
  return `细纹刻纸-外框${f}-中圈${m}-主体${c}.${ext}`
}

export function buildExportSvg(state: LabState, render: RenderResult): string {
  const f = unitById(state.frame).name
  const m = unitById(state.mid).name
  const c = unitById(state.core).name
  return toSvgString(render, `乐清细纹刻纸 · 三才式团花 | 外框:${f} 中圈:${m} 主体:${c} | 纹样语法实验室`)
}

/* ── 浏览器下载工具 ── */

export function downloadText(content: string, filename: string, mime: string): void {
  const blob = new Blob([content], { type: `${mime};charset=utf-8` })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = filename
  a.click()
  URL.revokeObjectURL(a.href)
}

/** 二进制下载（明信片 / AR 截图 / 分享卡共用） */
export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  // 立刻 revoke 会让部分浏览器下载到空文件，留一拍
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
