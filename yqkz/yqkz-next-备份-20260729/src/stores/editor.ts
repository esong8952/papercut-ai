import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ToolType, SymmetryMode, BrushPreset } from '@/types/editor'

export const useEditorStore = defineStore('editor', () => {
  const tool = ref<ToolType>('pencil')
  const color = ref('#1C1C1C')
  const brushSize = ref(2)
  const symmetry = ref<SymmetryMode>('none')
  const brushPreset = ref<BrushPreset>('fine-knife')
  const templateId = ref<string | null>(null)
  const showGuides = ref(true)

  const editorColors = ['#1C1C1C', '#4A5568', '#6B7B8D', '#2A5A3A', '#8B3A3A', '#5A98B5', '#FFFFFF']

  function setTool(t: ToolType) { tool.value = t }
  function setColor(c: string) { color.value = c }
  function setSymmetry(m: SymmetryMode) { symmetry.value = m }
  function cycleSymmetry() {
    const modes: SymmetryMode[] = ['none', 'horizontal', 'vertical', 'both', 'radial4', 'radial8']
    const i = modes.indexOf(symmetry.value)
    symmetry.value = modes[(i + 1) % modes.length]
  }

  return { tool, color, brushSize, symmetry, brushPreset, templateId, showGuides, editorColors, setTool, setColor, setSymmetry, cycleSymmetry }
})
