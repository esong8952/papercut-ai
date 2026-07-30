<script setup lang="ts">
import { useEditorStore } from '@/stores/editor'
import { useI18n } from 'vue-i18n'
import type { ToolType, SymmetryMode } from '@/types/editor'

const editor = useEditorStore()
const { t } = useI18n()

const tools: { id: ToolType; key: string; icon: string }[] = [
  { id: 'pencil', key: 'pencil', icon: '✏' },
  { id: 'eraser', key: 'eraser', icon: '◻' },
  { id: 'line', key: 'line', icon: '╱' },
  { id: 'rect', key: 'rect', icon: '▭' },
  { id: 'circle', key: 'circle', icon: '◯' },
]

const symmetries: SymmetryMode[] = ['none', 'horizontal', 'vertical', 'both', 'radial4', 'radial8']
const symLabels: Record<SymmetryMode, string> = {
  none: '关', horizontal: '水平', vertical: '垂直', both: '十字', radial4: '四象', radial8: '八象'
}

const emit = defineEmits<{
  (e: 'newCanvas'): void
  (e: 'undo'): void
  (e: 'export'): void
  (e: 'effect'): void
}>()
</script>

<template>
  <aside class="editor-sidebar" role="toolbar" aria-label="编辑器工具栏">
    <button class="editor-tool new-tool" @click="emit('newCanvas')" :aria-label="t('editor.newCanvas')">
      <span>＋</span><span class="tool-label">{{ t('editor.newCanvas') }}</span>
    </button>
    <div class="editor-sep" />
    <button
      v-for="t in tools" :key="t.id"
      class="editor-tool" :class="{ active: editor.tool === t.id }"
      @click="editor.setTool(t.id)"
      :aria-label="t('editor.' + t.key)"
      :aria-pressed="editor.tool === t.id"
    >
      <span class="tool-icon">{{ t.icon }}</span>
      <span class="tool-label">{{ t('editor.' + t.key) }}</span>
    </button>
    <div class="editor-sep" />
    <div class="editor-colors">
      <button
        v-for="c in editor.editorColors" :key="c"
        class="editor-color" :class="{ active: editor.color === c }"
        :style="{ background: c, border: c === '#FFFFFF' ? '1px solid var(--ink-4)' : 'none' }"
        @click="editor.setColor(c)"
        :aria-label="'颜色 ' + c"
      />
    </div>
    <div class="editor-sep" />
    <div class="brush-slider">
      <input type="range" min="1" max="20" v-model.number="editor.brushSize" class="brush-range" :aria-label="t('editor.brushSize')" />
      <span class="brush-val">{{ editor.brushSize }}px</span>
    </div>
    <div class="editor-sep" />
    <button class="editor-tool" @click="editor.cycleSymmetry()" :aria-label="t('editor.symmetry') + ': ' + symLabels[editor.symmetry]">
      <span class="tool-icon">⊕</span>
      <span class="tool-label">{{ symLabels[editor.symmetry] }}</span>
    </button>
    <div class="editor-sep" />
    <button class="editor-tool" @click="emit('undo')" :aria-label="t('editor.undo')">
      <span class="tool-icon">↩</span>
      <span class="tool-label">{{ t('editor.undo') }}</span>
    </button>
    <button class="editor-tool" @click="emit('export')" :aria-label="t('editor.export')">
      <span class="tool-icon">↓</span>
      <span class="tool-label">{{ t('editor.export') }}</span>
    </button>
    <button class="editor-tool" @click="emit('effect')" aria-label="刻纸效果">
      <span class="tool-icon">✦</span>
      <span class="tool-label">刻纸效果</span>
    </button>
  </aside>
</template>

<style scoped>
.editor-sidebar {
  width: 76px; background: var(--bg-2); border-right: 1px solid var(--sep);
  display: flex; flex-direction: column; align-items: center; padding: 8px 0; gap: 2px;
  overflow-y: auto;
}
.editor-tool {
  width: 56px; height: 44px; border-radius: 6px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  cursor: pointer; transition: all 0.2s;
  color: var(--ink-2); font-size: 10px; gap: 2px;
  border: 1px solid transparent;
}
.editor-tool:hover { color: var(--accent-l); background: var(--accent-dim); }
.editor-tool.active { color: var(--accent); background: var(--accent-dim); border-color: var(--accent); }
.new-tool { color: var(--accent); font-weight: 700; margin-bottom: 4px; }
.tool-icon { font-size: 16px; line-height: 1; }
.tool-label { font-family: var(--font-ui); font-size: 9px; white-space: nowrap; }
.editor-sep { width: 36px; height: 1px; background: var(--sep); margin: 3px 0; }
.editor-colors { display: flex; flex-direction: column; gap: 4px; align-items: center; }
.editor-color { width: 20px; height: 20px; border-radius: 50%; cursor: pointer; border: 2px solid transparent; transition: all 0.2s; }
.editor-color:hover { transform: scale(1.2); }
.editor-color.active { border-color: var(--accent-d); transform: scale(1.15); }
.brush-slider { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 4px 0; }
.brush-range { width: 48px; accent-color: var(--accent); cursor: pointer; }
.brush-val { font-family: var(--font-ui); font-size: 9px; color: var(--ink-3); }
</style>
