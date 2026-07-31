/**
 * 刻刀声引擎：Web Audio 程序化合成，零音频素材依赖。
 *
 * 声音设计对应真实刻纸的两层听感：
 * - 刀尖入纸的短促「嗒」——带通白噪声脉冲（2.2k~3.6kHz，指数衰减 ~70ms）
 * - 刀刃行进的纸屑「沙沙」——低通白噪声底衬（<1kHz，随刻制时长起伏）
 *
 * 默认静音；AudioContext 必须在用户手势内创建/恢复（浏览器自动播放策略）。
 */

const PREF_KEY = 'yqkz-sound-on'

class CarveSoundEngine {
  private ctx: AudioContext | null = null
  private master: GainNode | null = null
  private enabled = false
  /** 已排程的节点，换组合重刻时统一掐掉 */
  private live: Set<AudioScheduledSourceNode> = new Set()

  get isEnabled() {
    return this.enabled
  }

  /** 恢复上次偏好（仅读状态，不建 AudioContext——等用户手势） */
  loadPref(): boolean {
    try {
      this.enabled = localStorage.getItem(PREF_KEY) === '1'
    } catch {
      this.enabled = false
    }
    return this.enabled
  }

  /** 必须在用户手势（点击）调用链里执行 */
  setEnabled(on: boolean) {
    this.enabled = on
    try {
      localStorage.setItem(PREF_KEY, on ? '1' : '0')
    } catch {
      /* 隐私模式忽略 */
    }
    if (on) {
      this.ensureCtx()
      void this.ctx?.resume()
    } else {
      this.stop()
    }
  }

  private ensureCtx() {
    if (this.ctx) return
    const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext
    if (!AC) return
    this.ctx = new AC()
    this.master = this.ctx.createGain()
    this.master.gain.value = 0.55 // 总闸：留足余量避免多层叠加削波
    this.master.connect(this.ctx.destination)
  }

  /** 4 秒共享白噪声源料，各触发点随机取段避免听感重复 */
  private noiseBuf: AudioBuffer | null = null
  private noise(): AudioBuffer | null {
    if (!this.ctx) return null
    if (!this.noiseBuf) {
      const len = this.ctx.sampleRate * 4
      this.noiseBuf = this.ctx.createBuffer(1, len, this.ctx.sampleRate)
      const ch = this.noiseBuf.getChannelData(0)
      for (let i = 0; i < len; i++) ch[i] = Math.random() * 2 - 1
    }
    return this.noiseBuf
  }

  /** 单次落刀「嗒」：带通噪声脉冲，音高/时值随机微扰 */
  private tick(at: number) {
    if (!this.ctx || !this.master) return
    const buf = this.noise()
    if (!buf) return
    const src = this.ctx.createBufferSource()
    src.buffer = buf
    src.playbackRate.value = 0.9 + Math.random() * 0.25

    const bp = this.ctx.createBiquadFilter()
    bp.type = 'bandpass'
    bp.frequency.value = 2200 + Math.random() * 1400
    bp.Q.value = 7

    const g = this.ctx.createGain()
    const peak = 0.18 + Math.random() * 0.14
    g.gain.setValueAtTime(0.0001, at)
    g.gain.exponentialRampToValueAtTime(peak, at + 0.006)
    g.gain.exponentialRampToValueAtTime(0.0001, at + 0.07)

    src.connect(bp).connect(g).connect(this.master)
    const offset = Math.random() * 3
    src.start(at, offset, 0.1)
    this.live.add(src)
    src.onended = () => this.live.delete(src)
  }

  /** 纸屑底衬「沙沙」：低通噪声，包络托住整段刻制 */
  private bed(at: number, dur: number) {
    if (!this.ctx || !this.master) return
    const buf = this.noise()
    if (!buf) return
    const src = this.ctx.createBufferSource()
    src.buffer = buf
    src.loop = true

    const lp = this.ctx.createBiquadFilter()
    lp.type = 'lowpass'
    lp.frequency.value = 850

    const g = this.ctx.createGain()
    g.gain.setValueAtTime(0.0001, at)
    g.gain.exponentialRampToValueAtTime(0.045, at + 0.12)
    g.gain.setValueAtTime(0.045, at + Math.max(0.12, dur - 0.25))
    g.gain.exponentialRampToValueAtTime(0.0001, at + dur)

    src.connect(lp).connect(g).connect(this.master)
    src.start(at, Math.random() * 3)
    src.stop(at + dur + 0.05)
    this.live.add(src)
    src.onended = () => this.live.delete(src)
  }

  /**
   * 一个圈层的刻制音段：dur 秒内随机密度落刀 + 底衬。
   * 与 GSAP timeline 的 call() 同步触发，走 AudioContext 时钟对齐。
   */
  carveBurst(dur: number) {
    if (!this.enabled) return
    this.ensureCtx()
    if (!this.ctx || this.ctx.state !== 'running') return
    const t0 = this.ctx.currentTime + 0.02
    this.bed(t0, dur)
    let t = 0
    while (t < dur - 0.06) {
      this.tick(t0 + t)
      t += 0.055 + Math.random() * 0.075
    }
  }

  /** 开关确认反馈：单声轻「嗒」 */
  confirmTick() {
    this.ensureCtx()
    if (!this.ctx) return
    void this.ctx.resume().then(() => {
      if (this.ctx) this.tick(this.ctx.currentTime + 0.02)
    })
  }

  /** 掐掉所有已排程的声音（换组合重刻/关开关/卸载） */
  stop() {
    for (const src of this.live) {
      try {
        src.stop()
      } catch {
        /* 已停止的忽略 */
      }
    }
    this.live.clear()
  }
}

/** 全站单例：实验室刻制动画共用一个 AudioContext */
export const carveSound = new CarveSoundEngine()
