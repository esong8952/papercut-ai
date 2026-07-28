/* ================================================================
   ComfyUI 接入层：mock 优先，配置 VITE_COMFY_URL 后切换真实后端
   mock 策略：随机取一个经典组合渲染成 SVG，模拟「线稿 → 团花」转绘
   ================================================================ */

import { CLASSICS } from '@/core/pattern-data'
import { renderPattern, toSvgString } from '@/core/pattern-renderer'

export interface RepaintParams {
  /** 语法约束强度 0-100：越高越贴近传统构图 */
  grammarStrength: number
  /** 对称重数 */
  symmetry: 4 | 8 | 12
  /** 线条密度 0-100 */
  lineDensity: number
}

export interface RepaintResult {
  /** 结果图（dataURL） */
  image: string
  seed: number
  elapsedMs: number
  /** 是否为本地 mock 结果 */
  mock: boolean
}

const COMFY_URL: string = import.meta.env.VITE_COMFY_URL ?? ''

export function isMockMode(): boolean {
  return !COMFY_URL
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))

async function mockRepaint(_sketch: string, params: RepaintParams): Promise<RepaintResult> {
  const start = performance.now()
  // 模拟推理耗时：约束越强算得越久
  await sleep(1200 + params.grammarStrength * 8)

  const seed = Math.floor(Math.random() * 1_000_000)
  const pick = CLASSICS[seed % CLASSICS.length]
  const render = renderPattern({ frame: pick[0], mid: pick[1], core: pick[2] })
  const svg = toSvgString(render, `AI 转绘 mock 结果 · seed ${seed}`)

  return {
    image: 'data:image/svg+xml;utf8,' + encodeURIComponent(svg),
    seed,
    elapsedMs: Math.round(performance.now() - start),
    mock: true,
  }
}

async function realRepaint(sketch: string, params: RepaintParams): Promise<RepaintResult> {
  const start = performance.now()
  // TODO(comfyui)：接入真实工作流后替换——上传线稿、提交 prompt、轮询队列、取回图片
  const res = await fetch(`${COMFY_URL}/repaint`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ sketch, params }),
  })
  if (!res.ok) throw new Error(`ComfyUI 请求失败：${res.status}`)
  const data = (await res.json()) as { image: string; seed: number }
  return { image: data.image, seed: data.seed, elapsedMs: Math.round(performance.now() - start), mock: false }
}

export function repaint(sketch: string, params: RepaintParams): Promise<RepaintResult> {
  return isMockMode() ? mockRepaint(sketch, params) : realRepaint(sketch, params)
}
