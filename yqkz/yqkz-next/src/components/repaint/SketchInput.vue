<script setup lang="ts">
import { onMounted, ref } from 'vue'

/* 线稿输入板：原编辑器降级方案——只保留线稿工具，服务于 AI 转绘 */

type Tool = 'pencil' | 'line' | 'eraser'

const CSIZE = 640 // 画布内部分辨率
const canvasRef = ref<HTMLCanvasElement>()
const tool = ref<Tool>('pencil')
const lineWidth = ref(2.5)
const guideAxes = ref<0 | 4 | 8 | 12>(8)
const dirty = ref(false)

const tools: { id: Tool; label: string }[] = [
  { id: 'pencil', label: '铅笔' },
  { id: 'line', label: '直线' },
  { id: 'eraser', label: '橡皮' },
]
const widths = [
  { v: 1.5, label: '细' },
  { v: 2.5, label: '中' },
  { v: 4, label: '粗' },
]
const guideOptions: (0 | 4 | 8 | 12)[] = [0, 4, 8, 12]

let ctx: CanvasRenderingContext2D | null = null
let drawing = false
let lineStart: [number, number] | null = null
let lineSnapshot: ImageData | null = null
const undoStack: ImageData[] = []

function getCtx(): CanvasRenderingContext2D | null {
  if (!ctx && canvasRef.value) ctx = canvasRef.value.getContext('2d', { willReadFrequently: true })
  return ctx
}

function toCanvasPt(e: PointerEvent): [number, number] {
  const el = canvasRef.value!
  const rect = el.getBoundingClientRect()
  return [((e.clientX - rect.left) / rect.width) * CSIZE, ((e.clientY - rect.top) / rect.height) * CSIZE]
}

function pushUndo() {
  const c = getCtx()
  if (!c) return
  undoStack.push(c.getImageData(0, 0, CSIZE, CSIZE))
  if (undoStack.length > 25) undoStack.shift()
}

function applyStroke(c: CanvasRenderingContext2D) {
  c.lineCap = 'round'
  c.lineJoin = 'round'
  if (tool.value === 'eraser') {
    c.globalCompositeOperation = 'destination-out'
    c.lineWidth = 22
  } else {
    c.globalCompositeOperation = 'source-over'
    c.strokeStyle = '#14161A'
    c.lineWidth = lineWidth.value
  }
}

function onDown(e: PointerEvent) {
  const c = getCtx()
  if (!c) return
  canvasRef.value!.setPointerCapture(e.pointerId)
  pushUndo()
  drawing = true
  dirty.value = true
  const [x, y] = toCanvasPt(e)
  if (tool.value === 'line') {
    lineStart = [x, y]
    lineSnapshot = c.getImageData(0, 0, CSIZE, CSIZE)
    return
  }
  applyStroke(c)
  c.beginPath()
  c.moveTo(x, y)
  c.lineTo(x + 0.01, y + 0.01) // 单击也留点
  c.stroke()
}

function onMove(e: PointerEvent) {
  const c = getCtx()
  if (!c || !drawing) return
  const [x, y] = toCanvasPt(e)
  if (tool.value === 'line' && lineStart && lineSnapshot) {
    c.putImageData(lineSnapshot, 0, 0)
    applyStroke(c)
    c.beginPath()
    c.moveTo(lineStart[0], lineStart[1])
    c.lineTo(x, y)
    c.stroke()
    return
  }
  c.lineTo(x, y)
  c.stroke()
}

function onUp() {
  drawing = false
  lineStart = null
  lineSnapshot = null
  const c = getCtx()
  if (c) c.globalCompositeOperation = 'source-over'
}

function undo() {
  const c = getCtx()
  const snap = undoStack.pop()
  if (c && snap) c.putImageData(snap, 0, 0)
  if (!undoStack.length) dirty.value = false
}

function clearBoard() {
  const c = getCtx()
  if (!c) return
  pushUndo()
  c.clearRect(0, 0, CSIZE, CSIZE)
  dirty.value = false
}

/** 供父组件取线稿（白底 PNG） */
function getDataUrl(): string {
  const el = canvasRef.value!
  const out = document.createElement('canvas')
  out.width = CSIZE
  out.height = CSIZE
  const oc = out.getContext('2d')!
  oc.fillStyle = '#ffffff'
  oc.fillRect(0, 0, CSIZE, CSIZE)
  oc.drawImage(el, 0, 0)
  return out.toDataURL('image/png')
}

defineExpose({ getDataUrl, isEmpty: () => !dirty.value })

onMounted(() => {
  getCtx()
})
</script>

<template>
  <div class="sketch-input">
    <div class="tools">
      <div class="tg">
        <button
          v-for="t in tools" :key="t.id"
          class="tb" :class="{ active: tool === t.id }"
          @click="tool = t.id"
        >{{ t.label }}</button>
      </div>
      <div class="tg">
        <button
          v-for="w in widths" :key="w.v"
          class="tb" :class="{ active: lineWidth === w.v }"
          :disabled="tool === 'eraser'"
          @click="lineWidth = w.v"
        >{{ w.label }}</button>
      </div>
      <div class="tg">
        <button class="tb" @click="undo">撤销</button>
        <button class="tb" @click="clearBoard">清空</button>
      </div>
      <div class="tg">
        <span class="tl">辅助线</span>
        <button
          v-for="g in guideOptions" :key="g"
          class="tb" :class="{ active: guideAxes === g }"
          @click="guideAxes = g"
        >{{ g === 0 ? '关' : `${g}轴` }}</button>
      </div>
    </div>

    <div class="board">
      <!-- 对称辅助线（不进画布，仅视觉参考） -->
      <svg v-if="guideAxes" class="guides" viewBox="0 0 640 640" aria-hidden="true">
        <line
          v-for="i in guideAxes" :key="i"
          x1="320" y1="320"
          :x2="320 + 460 * Math.cos((Math.PI / 180) * ((360 / guideAxes) * i))"
          :y2="320 + 460 * Math.sin((Math.PI / 180) * ((360 / guideAxes) * i))"
        />
        <circle cx="320" cy="320" r="300" />
        <circle cx="320" cy="320" r="195" />
      </svg>
      <canvas
        ref="canvasRef"
        :width="CSIZE" :height="CSIZE"
        @pointerdown="onDown" @pointermove="onMove" @pointerup="onUp" @pointercancel="onUp"
      />
    </div>
  </div>
</template>

<style scoped>
.sketch-input { display: flex; flex-direction: column; gap: 12px; }

.tools { display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: center; }
.tg { display: flex; gap: 4px; align-items: center; }
.tl { font-size: 11px; letter-spacing: 0.04em; color: var(--ink-3); margin-right: 2px; }
.tb { padding: 6px 12px; font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 1.5px; color: var(--ink-2); background: var(--bg); border: 1px solid var(--line); cursor: pointer; transition: all 0.2s var(--ease-out); }
.tb:hover:not(:disabled) { border-color: var(--ink); color: var(--ink); }
.tb.active { border-color: var(--ink); color: var(--ink); background: var(--bg-2); }
.tb:disabled { opacity: 0.35; cursor: not-allowed; }

.board { position: relative; aspect-ratio: 1; background: var(--canvas); border: 1px solid var(--line); }
.board canvas { position: relative; z-index: 1; width: 100%; height: 100%; display: block; cursor: crosshair; touch-action: none; }
.guides { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 0; }
.guides line, .guides circle { stroke: var(--accent); stroke-width: 1; stroke-dasharray: 4 6; opacity: 0.3; fill: none; }
</style>
