/* ================================================================
   图像追踪目标的运行时编译（ar-track）
   官方流程要靠 CLI 预先编译 .mind 文件；本项目的明信片图案由前端
   确定性生成，故改为「现场编译」：同一份 state 画出的正面图，实物与
   AR 页拿到的像素完全一致，追踪目标与印出来的卡永远对得上，
   也就不存在忘记重新编译 .mind 的事故。
   编译约数秒，结果按图像内容哈希缓存进 IndexedDB，二次进页即时可用。
   ================================================================ */

import { get, set } from 'idb-keyval'

/** 缓存键前缀带版本号，mind-ar 数据格式升级时整批失效 */
const CACHE_PREFIX = 'yqkz-artrack-v2:'

/** FNV-1a 32 位：对图像编码串取指纹，任何一像素变化都换键 */
function fnv1a(str: string): string {
  let h = 0x811c9dc5
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i)
    h = Math.imul(h, 0x01000193)
  }
  return (h >>> 0).toString(36)
}

/** 目标图指纹：内容一致即复用缓存，与 state / 尺寸的拼接命名无关 */
export function imageKey(canvas: HTMLCanvasElement): string {
  return `${canvas.width}x${canvas.height}-${fnv1a(canvas.toDataURL('image/png'))}`
}

export type CompileProgress = (percent: number) => void

/**
 * 目标图 → mind-ar 特征数据（可直接喂 Controller.addImageTargetsFromBuffer）。
 * 命中缓存直接返回；编译失败向上抛，由调用方决定降级。
 */
export async function compileTrackTarget(
  canvas: HTMLCanvasElement,
  onProgress?: CompileProgress,
): Promise<Uint8Array> {
  const key = CACHE_PREFIX + imageKey(canvas)

  try {
    const hit = await get<Uint8Array>(key)
    if (hit?.byteLength) {
      onProgress?.(100)
      return hit
    }
  } catch {
    /* 隐私模式下 IndexedDB 不可用，退化为每次现编 */
  }

  // mind-ar 编译链路含 tfjs 与内联 worker，按需拉取，不进首屏包
  const { Compiler } = await import('mind-ar/dist/mindar-image.prod.js')
  const compiler = new Compiler()
  await compiler.compileImageTargets([canvas], (p) => onProgress?.(p))
  const buffer = compiler.exportData()

  try {
    await set(key, buffer)
  } catch {
    /* 写缓存失败不影响本次追踪 */
  }
  return buffer
}
