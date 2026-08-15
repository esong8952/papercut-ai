/* ================================================================
   苗韵物语式明信片生成（纯函数）：LabState → 可打印明信片 PNG
   正面既是实物明信片，也是 AR 图像追踪的目标图 —— 两者必须逐像素同源，
   故本模块内部自行 renderPattern，不接受外部渲染结果，保证确定性可复现。
   追踪友好性设计：题字竖栏在左、纹样偏右、印章 / 二维码 / 刀距标尺三处
   强特征错位分布 —— 整幅构图不对称，避免对称纹样导致的位姿漂移。
   尺寸：148×100mm @300dpi = 1748×1181px（国际标准明信片横版）
   ================================================================ */

import QRCode from 'qrcode'
import { PROJECT_URL } from './project-links'
import type { LabState } from './pattern-data'
import { SLOT_NAMES, unitById } from './pattern-data'
import { renderPattern, toSvgString } from './pattern-renderer'

/** 明信片规格：物理尺寸与 300dpi 像素尺寸的单一来源 */
export const POSTCARD = {
  mmW: 148,
  mmH: 100,
  dpi: 300,
  /** 设计坐标系宽高，所有绘制坐标以此为基准 */
  width: 1748,
  height: 1181,
} as const

export type PostcardSide = 'front' | 'back'

export interface PostcardOptions {
  /** 二维码目标地址（缺省由 postcardArUrl 按当前站点推导） */
  url?: string
  /** 正面题字，2~5 字（缺省按主体纹样推导，如「田字团花」） */
  inscription?: string
  /** 输出像素宽度（缺省 1748 可印；AR 编译追踪图时传小值提速） */
  width?: number
}

const W = POSTCARD.width
const H = POSTCARD.height

/* Canvas 读不到 CSS 变量，画布用色集中于此，值对应 tokens.css 亮色主题 */
const COLOR = {
  paper: '#F4F3ED',
  ink: '#161511',
  ink2: '#4B463B',
  ink3: '#8B8474',
  ink4: '#D9D6C9',
  accent: '#2B5C8F', // 数据 / 语法标注专用
  red: '#C23720', // 判定 / 品牌符号专用
} as const

const FONT_CN = '"Noto Serif SC", "Source Han Serif CN", "STSong", "SimSun", serif'
const FONT_MONO = '"IBM Plex Mono", "SFMono-Regular", Consolas, "Courier New", monospace'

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
function drawCross(ctx: CanvasRenderingContext2D, x: number, y: number, arm = 15): void {
  ctx.strokeStyle = COLOR.red
  ctx.lineWidth = 2.4
  ctx.beginPath()
  ctx.moveTo(x - arm, y)
  ctx.lineTo(x + arm, y)
  ctx.moveTo(x, y - arm)
  ctx.lineTo(x, y + arm)
  ctx.stroke()
}

/** 竖排文字（中式题款，自上而下） */
function drawVertical(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  gap: number,
): void {
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  let cy = y
  for (const ch of text) {
    ctx.fillText(ch, x, cy)
    cy += gap
  }
}

/** 朱砂阳文方印：朱底白字，四字竖读右起（右上→右下→左上→左下） */
function drawSeal(ctx: CanvasRenderingContext2D, x: number, y: number, size: number, chars: string): void {
  const r = size * 0.09
  ctx.fillStyle = COLOR.red
  ctx.beginPath()
  ctx.moveTo(x + r, y)
  ctx.arcTo(x + size, y, x + size, y + size, r)
  ctx.arcTo(x + size, y + size, x, y + size, r)
  ctx.arcTo(x, y + size, x, y, r)
  ctx.arcTo(x, y, x + size, y, r)
  ctx.closePath()
  ctx.fill()

  const half = size / 2
  const pos: [number, number][] = [
    [x + half * 1.5, y + half * 0.5], // 右上
    [x + half * 1.5, y + half * 1.5], // 右下
    [x + half * 0.5, y + half * 0.5], // 左上
    [x + half * 0.5, y + half * 1.5], // 左下
  ]
  ctx.fillStyle = COLOR.paper
  ctx.font = `${Math.round(size * 0.33)}px ${FONT_CN}`
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  for (let i = 0; i < 4 && i < chars.length; i++) {
    ctx.fillText(chars[i], pos[i][0], pos[i][1])
  }
}

/** 刀距标尺：一厘米十二刀的工艺硬数据可视化，同时提供强追踪特征 */
function drawRuler(ctx: CanvasRenderingContext2D, x: number, y: number, len: number): void {
  ctx.strokeStyle = COLOR.ink2
  ctx.lineWidth = 1.2
  ctx.beginPath()
  ctx.moveTo(x, y)
  ctx.lineTo(x + len, y)
  ctx.stroke()
  const step = len / 12
  for (let i = 0; i <= 12; i++) {
    const tall = i === 0 || i === 12
    ctx.beginPath()
    ctx.moveTo(x + i * step, y)
    ctx.lineTo(x + i * step, y - (tall ? 18 : 10))
    ctx.stroke()
  }
  ctx.fillStyle = COLOR.accent
  ctx.font = `15px ${FONT_MONO}`
  ctx.textAlign = 'left'
  ctx.textBaseline = 'top'
  ctx.fillText('1 cm / 12 CUTS / 0.5 mm', x, y + 10)
}

/** 虚线矩形（邮票框 / 裁切示意） */
function dashRect(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
): void {
  ctx.save()
  ctx.setLineDash([9, 7])
  ctx.strokeStyle = COLOR.ink4
  ctx.lineWidth = 1.6
  ctx.strokeRect(x, y, w, h)
  ctx.restore()
}

/** 二维码离屏 canvas（尺寸按目标像素给足，避免打印时模糊） */
async function makeQr(url: string, px: number): Promise<HTMLCanvasElement> {
  const c = document.createElement('canvas')
  await QRCode.toCanvas(c, url, {
    width: px,
    margin: 1,
    errorCorrectionLevel: 'M',
    color: { dark: COLOR.ink, light: COLOR.paper },
  })
  return c
}

/* ── 对外：链接与文案推导 ── */

/**
 * 明信片二维码指向的 AR 落地页。
 * 用当前站点 origin + pathname，因此「扫码进入的地址」与「生成二维码时的地址」
 * 天然同源 —— AR 页据此重建的正面图与实物明信片一致，追踪特征才对得上。
 */
export function postcardArUrl(state: LabState, origin?: string): string {
  const base =
    origin ??
    (typeof location !== 'undefined' ? location.origin + location.pathname : PROJECT_URL + '/')
  return `${base.replace(/#.*$/, '')}#/ar?f=${state.frame}&m=${state.mid}&c=${state.core}`
}

/** 缺省题字：主体纹样名去「纹」+「团花」，如 田字纹 → 田字团花 */
export function defaultInscription(state: LabState): string {
  return unitById(state.core).name.replace(/纹$/, '') + '团花'
}

/* ── 正面：纹样 + 题款 + 印章 + 二维码（= AR 追踪目标图）── */

async function paintFront(
  ctx: CanvasRenderingContext2D,
  state: LabState,
  opts: PostcardOptions,
): Promise<void> {
  const url = opts.url ?? postcardArUrl(state)
  const render = renderPattern(state)
  const names = {
    frame: unitById(state.frame).name,
    mid: unitById(state.mid).name,
    core: unitById(state.core).name,
  }

  ctx.fillStyle = COLOR.paper
  ctx.fillRect(0, 0, W, H)

  // 装裱双线（内细外粗，与全站纹样外圈同构）
  ctx.strokeStyle = COLOR.ink
  ctx.lineWidth = 2
  ctx.strokeRect(58, 58, W - 116, H - 116)
  ctx.strokeStyle = COLOR.ink4
  ctx.lineWidth = 1.2
  ctx.strokeRect(74, 74, W - 148, H - 148)

  for (const [cx, cy] of [
    [34, 34],
    [W - 34, 34],
    [34, H - 34],
    [W - 34, H - 34],
  ] as [number, number][]) {
    drawCross(ctx, cx, cy)
  }

  // 纹样：偏右布局（构图不对称是追踪稳定的前提）
  const svg = toSvgString(
    render,
    `乐清细纹刻纸 · 外框:${names.frame} 中圈:${names.mid} 主体:${names.core}`,
  )
  const img = await rasterizeSvg(svg)
  const size = 880
  ctx.drawImage(img, W - 148 - size, (H - size) / 2 - 14, size, size)

  // 左栏题款：大字竖排 + 语法竖注
  ctx.fillStyle = COLOR.ink
  ctx.font = `64px ${FONT_CN}`
  drawVertical(ctx, opts.inscription ?? defaultInscription(state), 208, 196, 86)

  ctx.fillStyle = COLOR.ink3
  ctx.font = `21px ${FONT_CN}`
  const note = (['frame', 'mid', 'core'] as const)
    .map((s) => `${SLOT_NAMES[s]}${unitById(state[s]).name}`)
    .join('　')
  drawVertical(ctx, note, 300, 200, 28)

  // 朱砂阳文印
  drawSeal(ctx, 162, 560, 96, '乐清细纹')

  // 二维码 + 引导语（明信片的「从静致动」入口）
  const qrPx = 214
  const qrX = 156
  const qrY = 736
  ctx.drawImage(await makeQr(url, qrPx * 2), qrX, qrY, qrPx, qrPx)
  ctx.fillStyle = COLOR.red
  ctx.font = `24px ${FONT_CN}`
  ctx.textAlign = 'left'
  ctx.textBaseline = 'alphabetic'
  ctx.fillText('扫码看它转起来', qrX + qrPx + 26, qrY + 86)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `13px ${FONT_MONO}`
  ctx.fillText('SCAN TO SEE IT MOVE', qrX + qrPx + 26, qrY + 116)
  ctx.fillText('AR · POINT AT THIS CARD', qrX + qrPx + 26, qrY + 140)

  // 刀距标尺（工艺硬数据 + 强特征）
  drawRuler(ctx, W - 148 - 420, H - 132, 420)

  // 页脚编号行
  ctx.fillStyle = COLOR.ink3
  ctx.font = `13px ${FONT_MONO}`
  ctx.textAlign = 'left'
  ctx.fillText(
    `SYM ${render.symmetry}×  ·  CUTS ${render.cuts}  ·  ${POSTCARD.mmW}×${POSTCARD.mmH}mm`,
    156,
    H - 96,
  )
}

/* ── 背面：留言 / 邮票 / 地址 + AR 使用说明 ── */

async function paintBack(
  ctx: CanvasRenderingContext2D,
  state: LabState,
  opts: PostcardOptions,
): Promise<void> {
  const url = opts.url ?? postcardArUrl(state)

  ctx.fillStyle = COLOR.paper
  ctx.fillRect(0, 0, W, H)
  ctx.strokeStyle = COLOR.ink4
  ctx.lineWidth = 1.2
  ctx.strokeRect(74, 74, W - 148, H - 148)

  for (const [cx, cy] of [
    [34, 34],
    [W - 34, 34],
    [34, H - 34],
    [W - 34, H - 34],
  ] as [number, number][]) {
    drawCross(ctx, cx, cy)
  }

  // 中缝
  const mid = Math.round(W * 0.54)
  ctx.strokeStyle = COLOR.ink4
  ctx.beginPath()
  ctx.moveTo(mid, 118)
  ctx.lineTo(mid, H - 118)
  ctx.stroke()

  // 左半：AR 三步说明（答辩现场评委照着做即可）
  ctx.fillStyle = COLOR.ink
  ctx.font = `26px ${FONT_CN}`
  ctx.textAlign = 'left'
  ctx.textBaseline = 'alphabetic'
  ctx.fillText('从静致动 · 三步', 132, 188)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `12px ${FONT_MONO}`
  ctx.fillText('FROM STILL TO MOVING', 132, 214)

  const steps = [
    ['壹', '手机相机扫正面二维码', 'SCAN THE QR CODE'],
    ['贰', '允许网页使用摄像头', 'ALLOW CAMERA ACCESS'],
    ['叁', '镜头对准明信片正面', 'AIM AT THE CARD FRONT'],
  ]
  let sy = 300
  for (const [han, cn, en] of steps) {
    ctx.fillStyle = COLOR.red
    ctx.font = `30px ${FONT_CN}`
    ctx.fillText(han, 132, sy)
    ctx.fillStyle = COLOR.ink2
    ctx.font = `24px ${FONT_CN}`
    ctx.fillText(cn, 186, sy)
    ctx.fillStyle = COLOR.ink3
    ctx.font = `12px ${FONT_MONO}`
    ctx.fillText(en, 186, sy + 26)
    sy += 116
  }

  // 左半底：留言线
  ctx.strokeStyle = COLOR.ink4
  ctx.lineWidth = 1
  for (let i = 0; i < 3; i++) {
    const y = 720 + i * 62
    ctx.beginPath()
    ctx.moveTo(132, y)
    ctx.lineTo(mid - 70, y)
    ctx.stroke()
  }
  ctx.fillStyle = COLOR.ink3
  ctx.font = `12px ${FONT_MONO}`
  ctx.fillText('MESSAGE', 132, 700)

  // 右半：邮票框 + 地址线
  const rx = mid + 70
  dashRect(ctx, W - 132 - 210, 132, 210, 252)
  ctx.fillStyle = COLOR.ink4
  ctx.font = `13px ${FONT_MONO}`
  ctx.textAlign = 'center'
  ctx.fillText('POSTAGE', W - 132 - 105, 266)

  ctx.textAlign = 'left'
  ctx.fillStyle = COLOR.ink3
  ctx.font = `12px ${FONT_MONO}`
  ctx.fillText('TO', rx, 460)
  ctx.strokeStyle = COLOR.ink4
  ctx.lineWidth = 1
  for (let i = 0; i < 3; i++) {
    const y = 512 + i * 62
    ctx.beginPath()
    ctx.moveTo(rx, y)
    ctx.lineTo(W - 132, y)
    ctx.stroke()
  }

  // 右半底：项目署名 + 小二维码
  const qrPx = 150
  ctx.drawImage(await makeQr(url, qrPx * 2), W - 132 - qrPx, H - 132 - qrPx, qrPx, qrPx)
  ctx.fillStyle = COLOR.ink2
  ctx.font = `20px ${FONT_CN}`
  ctx.fillText('乐清细纹刻纸 · 纹样语法实验室', rx, H - 200)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `12px ${FONT_MONO}`
  ctx.fillText('NATIONAL UNDERGRADUATE INNOVATION PROGRAM', rx, H - 172)
  ctx.fillText('HUMAN INTANGIBLE CULTURAL HERITAGE · 2009', rx, H - 150)
}

/* ── 主入口 ── */

/**
 * 生成明信片单面 canvas。
 * AR 页用同样的 state 与 url 调 'front'，即可得到与实物同源的追踪目标图；
 * 追踪编译传较小 width 可显著提速，特征点为归一化坐标，不影响匹配。
 */
export async function buildPostcard(
  state: LabState,
  side: PostcardSide = 'front',
  opts: PostcardOptions = {},
): Promise<HTMLCanvasElement> {
  const outW = opts.width ?? W
  const canvas = document.createElement('canvas')
  canvas.width = Math.round(outW)
  canvas.height = Math.round((outW / W) * H)
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D 上下文创建失败')
  ctx.scale(outW / W, outW / W)

  // 字体未就绪会画出回退字形，导致实物与 AR 追踪图不一致，必须等
  if (typeof document !== 'undefined' && document.fonts?.ready) {
    try {
      await document.fonts.ready
    } catch {
      /* 字体接口异常不阻断出图 */
    }
  }

  if (side === 'front') await paintFront(ctx, state, opts)
  else await paintBack(ctx, state, opts)
  return canvas
}

/** 明信片单面 PNG（下载 / 打印用） */
export async function buildPostcardPng(
  state: LabState,
  side: PostcardSide = 'front',
  opts: PostcardOptions = {},
): Promise<Blob> {
  const canvas = await buildPostcard(state, side, opts)
  return new Promise<Blob>((resolve, reject) => {
    canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('PNG 编码失败'))), 'image/png')
  })
}
