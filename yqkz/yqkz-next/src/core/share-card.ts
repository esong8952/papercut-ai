/* ================================================================
   分享卡生成（纯函数）：LabState + 评语 + 渲染结果 → PNG Blob
   Canvas 直绘，与 Vue / 组件解耦；逻辑尺寸 1080×1350，实际 2x 防模糊
   颜色语义铁律：靛蓝只用于数据（语法标注），朱砂只用于判定（评语标记）
   ================================================================ */

import QRCode from 'qrcode'
import type { LabState } from './pattern-data'
import { SLOT_NAMES, unitById } from './pattern-data'
import type { Verdict } from './grammar-rules'
import type { VerdictLevel } from './grammar-rules.data'
import type { RenderResult } from './pattern-renderer'
import { toSvgString } from './pattern-renderer'

export interface ShareCardOptions {
  /** 二维码指向的项目链接（缺省用占位链接） */
  url?: string
}

// TODO: 部署后替换为正式项目地址（二维码占位链接）
const PLACEHOLDER_URL = 'https://yqkz-lab.example.com'

/** 逻辑尺寸（社交分享 4:5 竖版） */
const W = 1080
const H = 1350
/** 物理放大倍率（防模糊） */
const DPR = 2

/* Canvas 读不到 CSS 变量，画布用色集中于此，值对应 tokens.css 亮色主题 */
const COLOR = {
  paper: '#F4F3ED', // --bg
  ink: '#161511', // --ink
  ink2: '#4B463B', // --ink-2
  ink3: '#8B8474', // --ink-3
  accent: '#2B5C8F', // --accent（数据 / 语法标注专用）
  red: '#C23720', // --red（判定专用）
  redD: '#8E2716', // --red-d
} as const

/* 字体栈对应 tokens.css 的 --font-cn / --font-mono */
const FONT_CN = '"Noto Serif SC", "Source Han Serif CN", "STSong", "SimSun", serif'
const FONT_MONO = '"IBM Plex Mono", "SFMono-Regular", Consolas, "Courier New", monospace'

/** 三等级视觉色规：判定色朱砂；rare 靛蓝为设计规范批准的例外 */
const LEVEL_META: Record<VerdictLevel, { mark: string; tag: string; color: string }> = {
  classic: { mark: '正', tag: '传统', color: COLOR.red },
  rare: { mark: '偏', tag: '少见', color: COLOR.accent },
  avoid: { mark: '忌', tag: '忌用', color: COLOR.redD },
}

/* ── 工具 ── */

/** SVG 字符串栅格化为 Image（必须 await onload，5s 超时 reject） */
function rasterizeSvg(svg: string, timeoutMs = 5000): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image()
    const timer = setTimeout(() => {
      img.src = ''
      reject(new Error('纹样栅格化超时，请重试'))
    }, timeoutMs)
    img.onload = () => {
      clearTimeout(timer)
      resolve(img)
    }
    img.onerror = () => {
      clearTimeout(timer)
      reject(new Error('纹样图像加载失败'))
    }
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)
  })
}

/** 朱砂十字（四角品牌符号） */
function drawCross(ctx: CanvasRenderingContext2D, x: number, y: number, arm = 14): void {
  ctx.strokeStyle = COLOR.red
  ctx.lineWidth = 2
  ctx.beginPath()
  ctx.moveTo(x - arm, y)
  ctx.lineTo(x + arm, y)
  ctx.moveTo(x, y - arm)
  ctx.lineTo(x, y + arm)
  ctx.stroke()
}

/** 超宽截断（按像素宽度，尾部加省略号） */
function clipText(ctx: CanvasRenderingContext2D, text: string, maxW: number): string {
  if (ctx.measureText(text).width <= maxW) return text
  let t = text
  while (t.length > 1 && ctx.measureText(t + '…').width > maxW) t = t.slice(0, -1)
  return t + '…'
}

/* ── 主入口 ── */

export async function buildShareCard(
  state: LabState,
  verdicts: Verdict[],
  render: RenderResult,
  opts: ShareCardOptions = {},
): Promise<Blob> {
  const canvas = document.createElement('canvas')
  canvas.width = W * DPR
  canvas.height = H * DPR
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D 上下文创建失败')
  ctx.scale(DPR, DPR)

  // 1. 纸色底
  ctx.fillStyle = COLOR.paper
  ctx.fillRect(0, 0, W, H)

  // 2. 四角朱砂十字品牌符号
  const inset = 48
  const corners: [number, number][] = [
    [inset, inset],
    [W - inset, inset],
    [inset, H - inset],
    [W - inset, H - inset],
  ]
  for (const [cx, cy] of corners) drawCross(ctx, cx, cy)

  // 品牌标题行（墨色）
  ctx.textAlign = 'center'
  ctx.textBaseline = 'alphabetic'
  ctx.fillStyle = COLOR.ink
  ctx.font = `26px ${FONT_CN}`
  ctx.fillText('乐清细纹刻纸 · 三才式团花', W / 2, 118)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `13px ${FONT_MONO}`
  ctx.fillText('YUEQING FINE-LINE PAPER-CUTTING · GRAMMAR LAB', W / 2, 148)

  // 3. 纹样 SVG 栅格化后居中绘制
  const names = {
    frame: unitById(state.frame).name,
    mid: unitById(state.mid).name,
    core: unitById(state.core).name,
  }
  const svg = toSvgString(
    render,
    `乐清细纹刻纸 · 外框:${names.frame} 中圈:${names.mid} 主体:${names.core}`,
  )
  const img = await rasterizeSvg(svg)
  const patternSize = 680
  ctx.drawImage(img, (W - patternSize) / 2, 190, patternSize, patternSize)

  // 4. 语法标注行（靛蓝 mono —— 数据层专用色）
  ctx.fillStyle = COLOR.accent
  ctx.font = `17px ${FONT_MONO}`
  ctx.textAlign = 'center'
  ctx.fillText(
    `${SLOT_NAMES.frame}·${names.frame}  /  ${SLOT_NAMES.mid}·${names.mid}  /  ${SLOT_NAMES.core}·${names.core}`,
    W / 2,
    934,
  )
  ctx.font = `12px ${FONT_MONO}`
  ctx.fillText(`SYM ${render.symmetry}×  ·  CUTS ${render.cuts}`, W / 2, 962)

  // 5. 评语行（三等级色规，判定色朱砂）
  const vx = 96
  const lineH = 46
  let vy = 1032
  const maxTextW = W - vx - 300 // 右侧给二维码留白
  for (const v of verdicts.slice(0, 5)) {
    const meta = LEVEL_META[v.level]
    // 圆形等级标记
    ctx.strokeStyle = meta.color
    ctx.lineWidth = 1.5
    ctx.beginPath()
    ctx.arc(vx + 14, vy - 6, 14, 0, Math.PI * 2)
    ctx.stroke()
    ctx.fillStyle = meta.color
    ctx.font = `14px ${FONT_CN}`
    ctx.textAlign = 'center'
    ctx.fillText(meta.mark, vx + 14, vy - 1)
    // 评语正文（淡墨）
    ctx.textAlign = 'left'
    ctx.fillStyle = COLOR.ink2
    ctx.font = `16px ${FONT_CN}`
    ctx.fillText(clipText(ctx, `${meta.tag} · ${v.text}`, maxTextW), vx + 42, vy)
    vy += lineH
  }

  // 6. 右下角二维码（离屏 canvas 生成后 drawImage）
  const qrSize = 132
  const qrInset = 72
  const qrCanvas = document.createElement('canvas')
  await QRCode.toCanvas(qrCanvas, opts.url ?? PLACEHOLDER_URL, {
    width: qrSize * DPR,
    margin: 1,
    color: { dark: COLOR.ink, light: COLOR.paper },
  })
  ctx.drawImage(qrCanvas, W - qrInset - qrSize, H - qrInset - qrSize, qrSize, qrSize)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `10px ${FONT_MONO}`
  ctx.textAlign = 'right'
  ctx.fillText('SCAN · 纹样语法实验室', W - qrInset, H - qrInset + 22)

  // 7. 导出 PNG Blob
  return new Promise<Blob>((resolve, reject) => {
    canvas.toBlob(
      (blob) => (blob ? resolve(blob) : reject(new Error('PNG 编码失败'))),
      'image/png',
    )
  })
}
