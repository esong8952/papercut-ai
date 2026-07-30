<script setup lang="ts">
import { onMounted, onUnmounted, nextTick, ref } from 'vue'
import { useEditorStore } from '@/stores/editor'
import { useCanvasEditor } from '@/composables/useCanvasEditor'
import EditorToolbar from '@/components/editor/EditorToolbar.vue'
import EditorCanvas from '@/components/editor/EditorCanvas.vue'
import ToastNotification from '@/components/shared/ToastNotification.vue'
import gsap from 'gsap'

const editor = useEditorStore()
const { canvasEl, canvasWrap, initCanvas, newCanvas, undo, exportPNG, applyPaperCutEffect } = useCanvasEditor()
const canvasComp = ref<InstanceType<typeof EditorCanvas> | null>(null)
const toast = ref({ show: false, message: '' })

onMounted(async () => {
  await nextTick()
  if (canvasComp.value) {
    canvasComp.value.canvasRef
    // Wait for DOM then init
    setTimeout(async () => {
      (canvasEl as any).value = canvasComp.value!.canvasRef
      ;(canvasWrap as any).value = canvasComp.value!.wrapRef
      await initCanvas()
      animateIn()
    }, 100)
  }
})

function animateIn() {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  gsap.fromTo('.editor-sidebar', { autoAlpha: 0, x: -16 }, { autoAlpha: 1, x: 0, duration: 0.35, ease: 'power2.out' })
}

function showToast(msg: string) { toast.value = { show: false, message: msg }; setTimeout(() => { toast.value.show = true }, 10) }

function handleNew() { newCanvas(); showToast('画布已清空') }
function handleUndo() { undo(); showToast('已撤销') }
function handleExport() { exportPNG(); showToast('已导出 PNG') }
function handleEffect() { applyPaperCutEffect(); showToast('刻纸效果已应用') }

// Keyboard shortcuts
function onKeydown(e: KeyboardEvent) {
  if (e.target !== document.body && (e.target as HTMLElement).tagName !== 'BODY') return
  const key = e.key.toLowerCase()
  if (e.ctrlKey && key === 'z') { e.preventDefault(); handleUndo() }
  if (e.ctrlKey && key === 's') { e.preventDefault(); handleExport() }
  const toolMap: Record<string, any> = { p: 'pencil', e: 'eraser', l: 'line', r: 'rect', c: 'circle' }
  if (toolMap[key]) editor.setTool(toolMap[key])
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div class="page-editor">
    <EditorToolbar
      @new-canvas="handleNew"
      @undo="handleUndo"
      @export="handleExport"
      @effect="handleEffect"
    />
    <EditorCanvas ref="canvasComp" />
    <ToastNotification :message="toast.message" :show="toast.show" @close="toast.show = false" />
  </div>
</template>

<style scoped>
.page-editor { height: 100%; display: flex; background: var(--bg); }
</style>
