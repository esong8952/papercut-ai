<script setup lang="ts">
import { ref, watch, onUnmounted } from 'vue'
import gsap from 'gsap'

const props = defineProps<{ svgString: string; active: boolean; speed: number }>()
const emit = defineEmits(['complete'])
const svgContainer = ref<HTMLElement | null>(null)
let tweens: gsap.core.Tween[] = []

watch(() => props.active, async (val) => {
  if (!svgContainer.value) return
  if (val) {
    await startReveal()
  } else {
    resetReveal()
  }
})

async function startReveal() {
  if (!svgContainer.value) return
  killTweens()
  const paths = svgContainer.value.querySelectorAll('path, circle, ellipse, line, rect, polygon')
  if (paths.length === 0) return
  
  resetReveal()
  await new Promise(r => setTimeout(r, 100))

  const duration = 3 / props.speed
  tweens = []
  paths.forEach((el: any, i: number) => {
    const len = el.getTotalLength ? el.getTotalLength() : 100
    el.style.strokeDasharray = len
    el.style.strokeDashoffset = len
    const t = gsap.to(el, {
      strokeDashoffset: 0,
      duration,
      delay: i * 0.04 / props.speed,
      ease: 'power1.inOut',
    })
    tweens.push(t)
  })
  await gsap.to({}, { duration: duration + paths.length * 0.04 / props.speed })
  emit('complete')
}

function resetReveal() {
  killTweens()
  if (!svgContainer.value) return
  const paths = svgContainer.value.querySelectorAll('path, circle, ellipse, line, rect, polygon')
  paths.forEach((el: any) => {
    gsap.set(el, { strokeDasharray: 'none', strokeDashoffset: 0, clearProps: 'all' })
  })
}

function killTweens() { tweens.forEach(t => t.kill()); tweens = [] }
onUnmounted(() => killTweens())
</script>

<template>
  <div ref="svgContainer" class="stroke-reveal" v-html="svgString" />
</template>

<style scoped>
.stroke-reveal { width: 100%; height: 100%; }
.stroke-reveal :deep(svg) { max-width: 100%; max-height: 60vh; }
</style>
