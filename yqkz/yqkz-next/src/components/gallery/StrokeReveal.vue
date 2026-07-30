<script setup lang="ts">
import { computed, ref, watch, onUnmounted } from 'vue'
import gsap from 'gsap'

const props = defineProps<{
  svgString: string
  active: boolean
  speed: number
  /** 圈层选择器（如 ['[data-layer="frame"]', …]）：传入时组间串行、组内错峰；未传时保持原有平铺错峰 */
  layerSelectors?: string[]
  /** lightbox 透光模式：暖黑底 + 暖白发光描边，模拟刻纸透光镂空 */
  mode?: 'normal' | 'lightbox'
}>()
const emit = defineEmits(['complete'])
const svgContainer = ref<HTMLElement | null>(null)
let tweens: gsap.core.Tween[] = []

const isLightbox = computed(() => props.mode === 'lightbox')

watch(() => props.active, async (val) => {
  if (!svgContainer.value) return
  if (val) {
    await startReveal()
  } else {
    resetReveal()
  }
})

const DRAWABLE = 'path, circle, ellipse, line, rect, polygon'

/** 按 layerSelectors 分组：组间串行，匹配不到任何组的元素归入最后一批 */
function groupPaths(container: HTMLElement): Element[][] {
  const all = Array.from(container.querySelectorAll(DRAWABLE))
  if (!props.layerSelectors?.length) return [all]
  const matched = new Set<Element>()
  const groups: Element[][] = []
  for (const sel of props.layerSelectors) {
    const group: Element[] = []
    container.querySelectorAll(sel).forEach((layerEl) => {
      const els = layerEl.matches(DRAWABLE) ? [layerEl] : Array.from(layerEl.querySelectorAll(DRAWABLE))
      for (const el of els) {
        if (matched.has(el)) continue
        matched.add(el)
        group.push(el)
      }
    })
    if (group.length) groups.push(group)
  }
  const rest = all.filter((el) => !matched.has(el))
  if (rest.length) groups.push(rest)
  return groups
}

async function startReveal() {
  if (!svgContainer.value) return
  killTweens()
  const groups = groupPaths(svgContainer.value).filter((g) => g.length > 0)
  if (groups.length === 0) return

  resetReveal()
  await new Promise(r => setTimeout(r, 100))

  const duration = 3 / props.speed
  tweens = []
  let groupOffset = 0
  for (const group of groups) {
    group.forEach((el: any, i: number) => {
      const len = el.getTotalLength ? el.getTotalLength() : 100
      el.style.strokeDasharray = len
      el.style.strokeDashoffset = len
      const t = gsap.to(el, {
        strokeDashoffset: 0,
        duration,
        delay: groupOffset + i * 0.04 / props.speed,
        ease: 'power1.inOut',
      })
      tweens.push(t)
    })
    // 组间串行：上一组最后一笔刻完，下一组才落刀
    groupOffset += duration + (group.length - 1) * 0.04 / props.speed
  }
  await gsap.to({}, { duration: groupOffset })
  emit('complete')
}

function resetReveal() {
  killTweens()
  if (!svgContainer.value) return
  const paths = svgContainer.value.querySelectorAll(DRAWABLE)
  paths.forEach((el: any) => {
    gsap.set(el, { strokeDasharray: 'none', strokeDashoffset: 0, clearProps: 'all' })
  })
}

function killTweens() { tweens.forEach(t => t.kill()); tweens = [] }
onUnmounted(() => killTweens())
</script>

<template>
  <div ref="svgContainer" class="stroke-reveal" :class="{ lightbox: isLightbox }" v-html="svgString" />
</template>

<style scoped>
.stroke-reveal { width: 100%; height: 100%; }
.stroke-reveal :deep(svg) { max-width: 100%; max-height: 60vh; }

/* 透光模式：暖黑衬底 + 暖白发光描边（透光新视觉，非 tokens 语义色） */
.stroke-reveal.lightbox { background: #141210; }
.stroke-reveal.lightbox :deep(svg) {
  filter: drop-shadow(0 0 4px rgba(255, 236, 200, 0.55)) drop-shadow(0 0 14px rgba(255, 214, 150, 0.3));
}
.stroke-reveal.lightbox :deep(path),
.stroke-reveal.lightbox :deep(circle),
.stroke-reveal.lightbox :deep(ellipse),
.stroke-reveal.lightbox :deep(line),
.stroke-reveal.lightbox :deep(rect),
.stroke-reveal.lightbox :deep(polygon) {
  stroke: #fff4e0; /* 暖白透光描边 */
}
</style>
