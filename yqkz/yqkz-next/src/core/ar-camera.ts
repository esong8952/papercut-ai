/* ================================================================
   AR 摄像头会话（纯 DOM，不依赖 three / Vue）
   一、能力预检：getUserMedia 要求安全上下文——localhost 与 https 可用，
       局域网 http 一律不可用，需提前告知而不是等用户点了才报错。
   二、实景合成截图：video 当前帧按 cover 映射铺底 + WebGL 画布叠加
       + 落款装裱，产出可直接分享的一张图。
   ================================================================ */

export type CameraFailure = 'insecure' | 'unsupported' | 'denied' | 'notfound' | 'busy' | 'error'

const FAIL_TEXT: Record<CameraFailure, string> = {
  insecure: '当前地址不是安全上下文，浏览器禁止调用摄像头（需 https 或 localhost）',
  unsupported: '此浏览器不支持摄像头采集（navigator.mediaDevices 缺失）',
  denied: '摄像头权限被拒绝，请在地址栏权限设置中允许后重试',
  notfound: '未检测到可用摄像头设备',
  busy: '摄像头被其他程序占用，请关闭后重试',
  error: '摄像头启动失败',
}

export class CameraError extends Error {
  kind: CameraFailure
  constructor(kind: CameraFailure) {
    super(FAIL_TEXT[kind])
    this.name = 'CameraError'
    this.kind = kind
  }
}

/** 开机前预检：返回不可用原因，null 表示可以尝试启动 */
export function cameraBlocker(): CameraFailure | null {
  if (typeof window === 'undefined') return 'unsupported'
  // localhost / 127.0.0.1 被浏览器视为安全上下文，演示机直连即可用
  if (!window.isSecureContext) return 'insecure'
  if (!navigator.mediaDevices?.getUserMedia) return 'unsupported'
  return null
}

function mapError(err: unknown): CameraError {
  const name = (err as { name?: string } | null)?.name ?? ''
  if (name === 'NotAllowedError' || name === 'SecurityError') return new CameraError('denied')
  if (name === 'NotFoundError' || name === 'OverconstrainedError') return new CameraError('notfound')
  if (name === 'NotReadableError' || name === 'AbortError') return new CameraError('busy')
  return new CameraError('error')
}

export interface CameraSession {
  video: HTMLVideoElement
  /** 释放轨道并清空 srcObject；重复调用安全 */
  stop(): void
}

/**
 * 启动摄像头并返回已就绪（有 videoWidth）的 video 元素。
 * 后置优先但不强制（exact 会在只有前置的笔记本上直接失败），
 * 分辨率给理想值 1280×720：太低影响图像追踪特征匹配，太高拖慢逐帧处理。
 */
export async function startCamera(facingMode: 'environment' | 'user' = 'environment'): Promise<CameraSession> {
  const blocked = cameraBlocker()
  if (blocked) throw new CameraError(blocked)

  let stream: MediaStream
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: { facingMode, width: { ideal: 1280 }, height: { ideal: 720 } },
    })
  } catch (err) {
    throw mapError(err)
  }

  const video = document.createElement('video')
  video.setAttribute('autoplay', '')
  video.setAttribute('muted', '')
  video.setAttribute('playsinline', '') // iOS Safari 不加会强制全屏播放
  video.muted = true
  video.srcObject = stream

  const stop = () => {
    stream.getTracks().forEach((t) => t.stop())
    video.srcObject = null
  }

  try {
    await new Promise<void>((resolve, reject) => {
      const timer = setTimeout(() => reject(new CameraError('error')), 8000)
      video.onloadedmetadata = () => {
        clearTimeout(timer)
        resolve()
      }
      video.onerror = () => {
        clearTimeout(timer)
        reject(new CameraError('error'))
      }
    })
    await video.play()
  } catch (err) {
    stop()
    throw err instanceof CameraError ? err : mapError(err)
  }

  return { video, stop }
}

/* ── 实景合成截图 ── */

const COLOR = { ink: '#14161A', paper: '#F4F5F6', red: '#C23720' } as const
const FONT_CN = '"Noto Sans SC Variable", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif'
const FONT_MONO = '"IBM Plex Mono", "SFMono-Regular", Consolas, "Courier New", monospace'

/** object-fit: cover 的源裁剪区域——与页面上 video 的显示方式保持一致 */
function coverCrop(sw: number, sh: number, dw: number, dh: number) {
  const scale = Math.max(dw / sw, dh / sh)
  const cw = dw / scale
  const ch = dh / scale
  return { sx: (sw - cw) / 2, sy: (sh - ch) / 2, sw: cw, sh: ch }
}

export interface SnapshotOptions {
  /** 底部题字（缺省不画） */
  caption?: string
  /** 输出宽度上限，等比缩放（缺省 1280） */
  width?: number
}

/**
 * 把摄像头画面与纹样画布合成为一张 PNG。
 * gl 画布必须以 preserveDrawingBuffer 创建，否则渲染帧结束即被清空、读出全透明。
 */
export async function composeSnapshot(
  video: HTMLVideoElement,
  gl: HTMLCanvasElement | null,
  opts: SnapshotOptions = {},
): Promise<Blob> {
  const outW = Math.round(opts.width ?? 1280)
  const vw = video.videoWidth || 1280
  const vh = video.videoHeight || 720
  // 画面比例跟随纹样画布（即用户所见的取景框），无画布时退回摄像头原始比例
  const ratio = gl && gl.width && gl.height ? gl.height / gl.width : vh / vw
  const outH = Math.round(outW * ratio)

  const canvas = document.createElement('canvas')
  canvas.width = outW
  canvas.height = outH
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Canvas 2D 上下文创建失败')

  const crop = coverCrop(vw, vh, outW, outH)
  ctx.drawImage(video, crop.sx, crop.sy, crop.sw, crop.sh, 0, 0, outW, outH)
  if (gl) ctx.drawImage(gl, 0, 0, outW, outH)

  // 四角朱砂十字（品牌符号，与全站装裱一致）
  const inset = Math.round(outW * 0.022)
  const arm = Math.max(7, Math.round(outW * 0.009))
  ctx.strokeStyle = COLOR.red
  ctx.lineWidth = 2
  for (const [x, y] of [
    [inset, inset],
    [outW - inset, inset],
    [inset, outH - inset],
    [outW - inset, outH - inset],
  ]) {
    ctx.beginPath()
    ctx.moveTo(x - arm, y)
    ctx.lineTo(x + arm, y)
    ctx.moveTo(x, y - arm)
    ctx.lineTo(x, y + arm)
    ctx.stroke()
  }

  // 落款：深色压条保证在任何实景底上都读得清
  const barH = Math.round(outH * 0.11)
  const grad = ctx.createLinearGradient(0, outH - barH, 0, outH)
  grad.addColorStop(0, 'rgba(10,9,8,0)')
  grad.addColorStop(1, 'rgba(10,9,8,0.62)')
  ctx.fillStyle = grad
  ctx.fillRect(0, outH - barH, outW, barH)

  ctx.textAlign = 'center'
  ctx.textBaseline = 'alphabetic'
  if (opts.caption) {
    ctx.fillStyle = COLOR.paper
    ctx.font = `${Math.round(outW * 0.019)}px ${FONT_CN}`
    ctx.fillText(opts.caption, outW / 2, outH - Math.round(barH * 0.44))
  }
  ctx.fillStyle = 'rgba(244,243,237,0.72)'
  ctx.font = `${Math.round(outW * 0.0105)}px ${FONT_MONO}`
  ctx.fillText('YUEQING FINE-LINE PAPERCUT · AR', outW / 2, outH - Math.round(barH * 0.18))

  return new Promise<Blob>((resolve, reject) => {
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('PNG 编码失败'))), 'image/png')
  })
}
