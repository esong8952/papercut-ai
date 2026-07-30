import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useEditorStore } from '@/stores/editor'
import type { ToolType, SymmetryMode } from '@/types/editor'

let fabricModule: any = null

export function useCanvasEditor() {
  const editor = useEditorStore()
  const canvasEl = ref<HTMLCanvasElement | null>(null)
  const canvasWrap = ref<HTMLElement | null>(null)
  const canvasW = ref(860)
  const canvasH = ref(580)
  let fc: any = null
  let drawing = false
  let startX = 0
  let startY = 0
  let currentShape: any = null
  const historyStack: string[] = []
  let historyIdx = -1

  async function ensureFabric() {
    if (!fabricModule) {
      fabricModule = await import('fabric')
    }
    return fabricModule
  }

  function getSymmetryPositions(x: number, y: number, mode: SymmetryMode, cx: number, cy: number): Array<{x: number; y: number}> {
    const positions: Array<{x: number; y: number}> = [{ x, y }]
    if (mode === 'horizontal') positions.push({ x: 2 * cx - x, y })
    if (mode === 'vertical') positions.push({ x, y: 2 * cy - y })
    if (mode === 'both') { positions.push({ x: 2 * cx - x, y }); positions.push({ x, y: 2 * cy - y }); positions.push({ x: 2 * cx - x, y: 2 * cy - y }) }
    if (mode === 'radial4' || mode === 'radial8') {
      const count = mode === 'radial4' ? 4 : 8
      for (let i = 1; i < count; i++) {
        const angle = (Math.PI * 2 / count) * i
        const dx = x - cx; const dy = y - cy
        const rx = cx + dx * Math.cos(angle) - dy * Math.sin(angle)
        const ry = cy + dx * Math.sin(angle) + dy * Math.cos(angle)
        positions.push({ x: rx, y: ry })
      }
    }
    return positions
  }

  async function initCanvas() {
    if (!canvasEl.value || !canvasWrap.value) return
    const f = await ensureFabric()
    const w = canvasWrap.value.clientWidth
    const h = canvasWrap.value.clientHeight
    canvasW.value = Math.min(w - 80, 960)
    canvasH.value = Math.min(h - 80, 640)

    if (fc) fc.dispose()
    fc = new f.Canvas(canvasEl.value, {
      width: canvasW.value,
      height: canvasH.value,
      backgroundColor: '#FFFFFF',
      isDrawingMode: true,
    })
    fc.freeDrawingBrush.width = editor.brushSize
    fc.freeDrawingBrush.color = editor.color
    
    setupEvents(f)
    saveHistory()
  }

  function setupEvents(f: any) {
    if (!fc) return
    fc.off('mouse:down'); fc.off('mouse:move'); fc.off('mouse:up')
    
    fc.on('mouse:down', (o: any) => {
      drawing = true
      const p = fc.getPointer(o.e)
      startX = p.x; startY = p.y

      if (editor.tool === 'pencil' || editor.tool === 'eraser') {
        fc.isDrawingMode = true
        fc.freeDrawingBrush.color = editor.tool === 'eraser' ? '#FFFFFF' : editor.color
        fc.freeDrawingBrush.width = editor.tool === 'eraser' ? editor.brushSize * 4 : editor.brushSize
      } else {
        fc.isDrawingMode = false
        if (editor.tool === 'rect') {
          currentShape = new f.Rect({ left: startX, top: startY, width: 0, height: 0, stroke: editor.color, fill: 'transparent', strokeWidth: editor.brushSize })
          fc.add(currentShape)
        } else if (editor.tool === 'circle') {
          currentShape = new f.Ellipse({ left: startX, top: startY, rx: 0, ry: 0, stroke: editor.color, fill: 'transparent', strokeWidth: editor.brushSize, originX: 'center', originY: 'center' })
          fc.add(currentShape)
        } else if (editor.tool === 'line') {
          currentShape = new f.Line([startX, startY, startX, startY], { stroke: editor.color, strokeWidth: editor.brushSize })
          fc.add(currentShape)
        }
      }
    })

    fc.on('mouse:move', (o: any) => {
      if (!drawing || !currentShape) return
      const p = fc.getPointer(o.e)
      if (editor.tool === 'rect') {
        currentShape.set({ width: p.x - startX, height: p.y - startY })
      } else if (editor.tool === 'circle') {
        const rx = Math.abs(p.x - startX) / 2
        const ry = Math.abs(p.y - startY) / 2
        currentShape.set({ rx, ry, left: (startX + p.x) / 2, top: (startY + p.y) / 2 })
      } else if (editor.tool === 'line') {
        currentShape.set({ x2: p.x, y2: p.y })
      }
      fc.renderAll()
    })

    fc.on('mouse:up', () => {
      if (!drawing) return
      drawing = false
      if (currentShape && editor.symmetry !== 'none') {
        const cx = canvasW.value / 2; const cy = canvasH.value / 2
        const positions = getSymmetryPositions(startX, startY, editor.symmetry, cx, cy)
        for (let i = 1; i < positions.length; i++) {
          currentShape.clone((cloned: any) => { fc.add(cloned) })
        }
        fc.renderAll()
      }
      currentShape = null
      saveHistory()
    })
  }

  function saveHistory() {
    if (!fc) return
    historyStack.splice(historyIdx + 1)
    historyStack.push(JSON.stringify(fc.toJSON()))
    if (historyStack.length > 50) historyStack.shift()
    historyIdx = historyStack.length - 1
  }

  function undo() {
    if (!fc || historyIdx <= 0) return
    historyIdx--
    fc.loadFromJSON(JSON.parse(historyStack[historyIdx]), () => { fc.renderAll() })
  }

  function newCanvas() {
    if (!fc) return
    fc.clear()
    fc.backgroundColor = '#FFFFFF'
    fc.renderAll()
    saveHistory()
  }

  function exportPNG() {
    if (!fc) return
    const dataURL = fc.toDataURL({ format: 'png', multiplier: 2 })
    const link = document.createElement('a')
    link.download = '乐清细纹刻纸_' + new Date().toISOString().slice(0, 10) + '.png'
    link.href = dataURL
    link.click()
  }

  function applyPaperCutEffect() {
    if (!fc) return
    const ctx = (fc as any).getContext()
    const imageData = ctx.getImageData(0, 0, canvasW.value, canvasH.value)
    const d = imageData.data
    for (let i = 0; i < d.length; i += 4) {
      const avg = (d[i] + d[i + 1] + d[i + 2]) / 3
      const v = avg > 180 ? 255 : 0
      d[i] = v; d[i + 1] = v; d[i + 2] = v
    }
    ctx.putImageData(imageData, 0, 0)
    fc.renderAll()
    saveHistory()
  }

  function setTemplate(svgString: string) {
    if (!fc) return
    fCanvas.getObjects().forEach((o: any) => { if (o._template) fc.remove(o) })
    // Template rendering via Fabric's SVG parser would go here
    // Simplified: set background pattern
    saveHistory()
  }

  let fCanvas: any = null
  function getFc() { return fc }

  onUnmounted(() => { if (fc) fc.dispose() })

  return {
    canvasEl, canvasWrap, canvasW, canvasH,
    initCanvas, newCanvas, undo, exportPNG,
    applyPaperCutEffect, setTemplate, getFc,
  }
}
