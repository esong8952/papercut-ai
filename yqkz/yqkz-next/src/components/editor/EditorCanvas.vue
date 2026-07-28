<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useEditorStore } from '@/stores/editor'

const editor = useEditorStore()
const canvasRef = ref<HTMLCanvasElement | null>(null)
const wrapRef = ref<HTMLElement | null>(null)

defineExpose({ canvasRef, wrapRef })
</script>

<template>
  <div ref="wrapRef" class="editor-canvas-wrap">
    <div class="canvas-container">
      <canvas ref="canvasRef" />
      <span class="canvas-hint">P=画笔 E=橡皮 L=直线 R=矩形 C=圆形 Ctrl+Z=撤销 Ctrl+S=导出</span>
    </div>
  </div>
</template>

<style scoped>
.editor-canvas-wrap {
  flex: 1; display: flex; align-items: center; justify-content: center;
  background: repeating-conic-gradient(var(--bg-2) 0% 25%, transparent 0% 50%) 50% / 20px 20px;
  position: relative; overflow: hidden;
}
.canvas-container {
  background: var(--canvas); border: 1px solid var(--canvas-bdr);
  box-shadow: var(--shadow); position: relative;
}
.canvas-container canvas { display: block; cursor: crosshair; }
.canvas-hint {
  position: absolute; bottom: 8px; left: 50%; transform: translateX(-50%);
  font-family: var(--font-ui); font-size: 10px; color: var(--ink-4);
  opacity: 0.5; pointer-events: none; white-space: nowrap;
}
</style>
