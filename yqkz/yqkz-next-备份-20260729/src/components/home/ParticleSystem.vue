<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import gsap from 'gsap'

const particles = ref<{ id: number; x: number; y: number; size: number; delay: number }[]>([])
const COUNT = 35

onMounted(() => {
  for (let i = 0; i < COUNT; i++) {
    particles.value.push({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 100,
      size: 1 + Math.random() * 2.5,
      delay: Math.random() * 3,
    })
  }
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  gsap.utils.toArray('.particle-dot').forEach((el: any, i: number) => {
    gsap.to(el, {
      opacity: 0.15 + Math.random() * 0.25,
      scale: 0.6 + Math.random() * 0.8,
      x: (Math.random() - 0.5) * 24,
      duration: 2 + Math.random() * 3,
      repeat: -1,
      yoyo: true,
      ease: 'sine.inOut',
      delay: particles.value[i].delay,
    })
  })
})

onUnmounted(() => {
  gsap.killTweensOf('.particle-dot')
})
</script>

<template>
  <div class="particles" aria-hidden="true">
    <span
      v-for="p in particles" :key="p.id"
      class="particle-dot"
      :style="{ left: p.x + '%', top: p.y + '%', width: p.size + 'px', height: p.size + 'px' }"
    />
  </div>
</template>

<style scoped>
.particles {
  position: absolute; inset: 0; overflow: hidden; pointer-events: none; z-index: 0;
}
.particle-dot {
  position: absolute;
  border-radius: 50%;
  background: var(--accent);
  opacity: 0.08;
}
</style>
