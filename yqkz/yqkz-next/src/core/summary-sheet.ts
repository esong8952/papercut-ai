/* ================================================================
   一页纸项目摘要（纯函数）：答辩后发给评委的留档物，A4 竖版 PNG。
   Canvas 直绘复用 share-card 的画法；逻辑 1240×1754（A4 150dpi），
   DPR 2 实绘 2480×3508，直接可打印。
   颜色语义铁律：靛蓝只用于数据层，朱砂只用于品牌符号与当期标记。
   ================================================================ */

import QRCode from 'qrcode'
import { siteBase } from './project-links'
import { CLASSICS, DEFAULT_STATE, UNITS } from './pattern-data'
import { GLOBAL_RULES, PAIR_RULES, SLOT_RULES } from './grammar-rules.data'
import { renderPattern, toSvgString } from './pattern-renderer'

/** A4 竖版逻辑尺寸（150dpi），DPR 2 后达印刷级 */
const W = 1240
const H = 1754
const DPR = 2
/** 页边距（装裱留白） */
const M = 88

const COLOR = {
  paper: '#F4F5F6',
  card: '#FCFDFD',
  ink: '#14161A',
  ink2: '#4A4F57',
  ink3: '#7B828C',
  ink4: '#B9BEC6',
  accent: '#14161A',
  red: '#C23720',
} as const

const FONT_CN = '"Noto Sans SC Variable", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif'
const FONT_MONO = '"IBM Plex Mono", "SFMono-Regular", Consolas, "Courier New", monospace'

/* ── 文案（与关于页 / 申报书口径一致，此处为纸面精简版） ── */

const TITLE = 'AI 语义操作视角下乐清细纹刻纸数字化保护与活化设计'
const BADGE = '国家级大学生创新创业训练计划项目 · 创新训练项目'
const INTRO =
  '乐清细纹刻纸的价值不只在图案，更在一套代代口传的构图规矩。本项目把这套规矩整理为可计算的' +
  '纹样语法体系，让 AI 先学会规矩、再动刀生成——从语法采集、数据构建到模型训练与效果对比，' +
  '每一期成果都对着传承人的标准来量，实现语义驱动的非遗活化。'

const INNOVATIONS = [
  { no: '01', title: '可计算的纹样语法体系', desc: '口传构图规矩 → 规则表驱动的语法引擎，外框—中圈—主体逐层校验。' },
  { no: '02', title: '圈层绑定的创作交互', desc: '纹样单元按语法标签归位圈层，违规组合实时弹出传承人评语。' },
  { no: '03', title: '传承人在环的评判闭环', desc: '语法标注集驱动 LoRA 训练，FID / SSIM 与传承人评分双轨量化。' },
]

const PHASES = [
  { no: '一', name: '语法采集', out: '纹样单元库 · 语法规则表 · 语法实验室工具', active: true },
  { no: '二', name: '数据构建', out: 'JSON 语法标注数据集', active: false },
  { no: '三', name: '模型训练', out: '细纹刻纸 LoRA 模型权重', active: false },
  { no: '四', name: '效果对比', out: '量化评估报告（FID / SSIM / 传承人评分）', active: false },
]

/* ── 工具 ── */

function rasterizeSvg(svg: string, timeoutMs = 5000): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image()
    const timer = setTimeout(() => {
      img.src = ''
      reject(new Error('纹样栅格化超时，请重试'))
    }, timeoutMs)
    img.onload = () => { clearTimeout(timer); resolve(img) }
    img.onerror = () => { clearTimeout(timer); reject(new Error('纹样图像加载失败')) }
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)
  })
}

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

/** CJK 逐字换行（返回实际占用高度） */
function wrapText(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  maxW: number,
  lineH: number,
): number {
  let line = ''
  let dy = 0
  for (const ch of text) {
    if (ctx.measureText(line + ch).width > maxW) {
      ctx.fillText(line, x, y + dy)
      line = ch
      dy += lineH
    } else {
      line += ch
    }
  }
  if (line) {
    ctx.fillText(line, x, y + dy)
    dy += lineH
  }
  return dy
}

/** 区块标题：中文题 + 右延墨线（与关于页 sec-title 同构） */
function sectionTitle(ctx: CanvasRenderingContext2D, text: string, y: number): void {
  ctx.textAlign = 'left'
  ctx.fillStyle = COLOR.ink
  ctx.font = `500 24px ${FONT_CN}`
  ctx.fillText(text, M, y)
  const tw = ctx.measureText(text).width
  ctx.strokeStyle = COLOR.ink4
  ctx.lineWidth = 1
  ctx.beginPath()
  ctx.moveTo(M + tw + 22, y - 8)
  ctx.lineTo(W - M, y - 8)
  ctx.stroke()
}

/* ── 主入口 ── */

export async function buildSummarySheet(): Promise<Blob> {
  const canvas = document.createElement('canvas')
  canvas.width = W * DPR
  canvas.height = H * DPR
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D 上下文创建失败')
  ctx.scale(DPR, DPR)

  // 1. 纸底 + 四角朱砂十字
  ctx.fillStyle = COLOR.paper
  ctx.fillRect(0, 0, W, H)
  const ci = 52
  for (const [cx, cy] of [[ci, ci], [W - ci, ci], [ci, H - ci], [W - ci, H - ci]] as const) {
    drawCross(ctx, cx, cy)
  }

  // 2. 页眉：徽标框 + 项目全称 + 英文落款
  ctx.textAlign = 'center'
  ctx.textBaseline = 'alphabetic'
  ctx.font = `15px ${FONT_CN}`
  const bw = ctx.measureText(BADGE).width + 56
  ctx.strokeStyle = COLOR.ink2
  ctx.lineWidth = 1
  ctx.strokeRect((W - bw) / 2, 96, bw, 40)
  ctx.fillStyle = COLOR.ink2
  ctx.fillText(BADGE, W / 2, 122)

  ctx.fillStyle = COLOR.ink
  ctx.font = `500 30px ${FONT_CN}`
  ctx.fillText(TITLE, W / 2, 188)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `12px ${FONT_MONO}`
  ctx.fillText('YUEQING FINE-LINE PAPERCUT × AI · PROJECT ONE-PAGER · 2026', W / 2, 216)

  // 3. 左：默认经典组合纹样图（装裱细框）；右：项目简介 + 研究基座
  const py = 258
  const ps = 380
  const svg = toSvgString(renderPattern({ ...DEFAULT_STATE }), '乐清细纹刻纸 · 三才式团花')
  const img = await rasterizeSvg(svg)
  ctx.strokeStyle = COLOR.ink4
  ctx.strokeRect(M, py, ps, ps)
  ctx.drawImage(img, M + 10, py + 10, ps - 20, ps - 20)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `10px ${FONT_MONO}`
  ctx.textAlign = 'center'
  ctx.fillText('SANCAI COMPOSITION · 三才式团花', M + ps / 2, py + ps + 26)

  const rx = M + ps + 44 // 右栏起点
  const rw = W - M - rx
  ctx.textAlign = 'left'
  ctx.fillStyle = COLOR.ink2
  ctx.font = `15px ${FONT_CN}`
  const introH = wrapText(ctx, INTRO, rx, py + 26, rw, 30)

  // 研究基座：2×2 数据格（实时统计自规则表，纸面与网页同源）
  const stats = [
    { n: UNITS.length, unit: '个', label: '纹样单元' },
    { n: SLOT_RULES.length + PAIR_RULES.length + GLOBAL_RULES.length, unit: '条', label: '语法规则' },
    { n: CLASSICS.length, unit: '组', label: '经典组合' },
    { n: 3, unit: '层', label: '圈层结构' },
  ]
  const gy = py + 26 + introH + 18
  const cellW = rw / 2
  const cellH = 74
  ctx.strokeStyle = COLOR.ink4
  ctx.strokeRect(rx, gy, rw, cellH * 2)
  ctx.beginPath()
  ctx.moveTo(rx + cellW, gy)
  ctx.lineTo(rx + cellW, gy + cellH * 2)
  ctx.moveTo(rx, gy + cellH)
  ctx.lineTo(rx + rw, gy + cellH)
  ctx.stroke()
  stats.forEach((s, i) => {
    const x = rx + (i % 2) * cellW
    const y = gy + Math.floor(i / 2) * cellH
    ctx.fillStyle = COLOR.accent
    ctx.font = `34px ${FONT_MONO}`
    ctx.fillText(String(s.n), x + 22, y + 48)
    const nw = ctx.measureText(String(s.n)).width
    ctx.fillStyle = COLOR.ink3
    ctx.font = `13px ${FONT_CN}`
    ctx.fillText(s.unit, x + 22 + nw + 4, y + 48)
    ctx.fillStyle = COLOR.ink2
    ctx.font = `14px ${FONT_CN}`
    ctx.fillText(s.label, x + cellW - 22 - ctx.measureText(s.label).width, y + 46)
  })

  // 4. 创新点
  let y = 758
  sectionTitle(ctx, '创新点', y)
  y += 34
  for (const it of INNOVATIONS) {
    ctx.fillStyle = COLOR.accent
    ctx.font = `24px ${FONT_MONO}`
    ctx.fillText(it.no, M, y + 26)
    ctx.fillStyle = COLOR.ink
    ctx.font = `500 18px ${FONT_CN}`
    ctx.fillText(it.title, M + 62, y + 22)
    ctx.fillStyle = COLOR.ink2
    ctx.font = `14px ${FONT_CN}`
    wrapText(ctx, it.desc, M + 62, y + 50, W - M * 2 - 62, 26)
    y += 96
  }

  // 5. 技术路线：四期横排卡（当期朱砂描边）
  y += 12
  sectionTitle(ctx, '技术路线', y)
  y += 34
  const gap = 18
  const cw = (W - M * 2 - gap * 3) / 4
  const chh = 150
  PHASES.forEach((p, i) => {
    const x = M + i * (cw + gap)
    ctx.fillStyle = COLOR.card
    ctx.fillRect(x, y, cw, chh)
    ctx.strokeStyle = p.active ? COLOR.red : COLOR.ink4
    ctx.lineWidth = p.active ? 1.5 : 1
    ctx.strokeRect(x, y, cw, chh)
    ctx.fillStyle = p.active ? COLOR.red : COLOR.ink3
    ctx.font = `13px ${FONT_CN}`
    ctx.fillText(`第${p.no}期${p.active ? ' · 进行中' : ''}`, x + 16, y + 30)
    ctx.fillStyle = COLOR.ink
    ctx.font = `500 17px ${FONT_CN}`
    ctx.fillText(p.name, x + 16, y + 58)
    ctx.fillStyle = COLOR.ink2
    ctx.font = `11.5px ${FONT_CN}`
    wrapText(ctx, p.out, x + 16, y + 84, cw - 32, 20)
  })
  y += chh

  // 6. 页脚：左二维码 + 右落款（墨线上压）
  const fy = H - 210
  ctx.strokeStyle = COLOR.ink4
  ctx.lineWidth = 1
  ctx.beginPath()
  ctx.moveTo(M, fy)
  ctx.lineTo(W - M, fy)
  ctx.stroke()

  const qrSize = 116
  const qrCanvas = document.createElement('canvas')
  await QRCode.toCanvas(qrCanvas, siteBase(), {
    width: qrSize * DPR,
    margin: 1,
    color: { dark: COLOR.ink, light: COLOR.paper },
  })
  ctx.drawImage(qrCanvas, M, fy + 24, qrSize, qrSize)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `10px ${FONT_MONO}`
  ctx.textAlign = 'left'
  ctx.fillText('SCAN · 纹样语法实验室', M + qrSize + 18, fy + 58)
  ctx.fillStyle = COLOR.ink2
  ctx.font = `13px ${FONT_CN}`
  ctx.fillText('扫码进入语法实验室，亲手拼一幅合规矩的团花', M + qrSize + 18, fy + 86)

  ctx.textAlign = 'right'
  ctx.fillStyle = COLOR.ink2
  ctx.font = `13px ${FONT_CN}`
  ctx.fillText('项目类别 · 创新训练项目', W - M, fy + 58)
  ctx.fillText('技术路线 · 纹样语法体系 → LoRA 训练 → 传承人评判', W - M, fy + 86)
  ctx.fillStyle = COLOR.ink3
  ctx.font = `10px ${FONT_MONO}`
  ctx.fillText('YUEQING FINE-LINE PAPERCUT × AI · 2026', W - M, fy + 116)

  // 7. 导出 PNG Blob
  return new Promise<Blob>((resolve, reject) => {
    canvas.toBlob(
      (blob) => (blob ? resolve(blob) : reject(new Error('PNG 编码失败'))),
      'image/png',
    )
  })
}
