<script setup lang="ts">
import { ref, watch } from 'vue'
import gsap from 'gsap'

const props = defineProps<{ message: string; show: boolean }>()
const emit = defineEmits(['close'])
const el = ref<HTMLElement>()

watch(() => props.show, async (val) => {
  if (val && el.value) {
    gsap.fromTo(el.value, { autoAlpha: 0, y: 8 }, { autoAlpha: 1, y: 0, duration: 0.25, ease: 'power2.out' })
    await new Promise(r => setTimeout(r, 2200))
    if (el.value) {
      gsap.to(el.value, { autoAlpha: 0, y: -8, duration: 0.3, onComplete: () => emit('close') })
    }
  }
})
</script>

<template>
  <Teleport to="body">
    <div
      v-if="show"
      ref="el"
      class="toast"
      role="status"
      aria-live="polite"
    >
      {{ message }}
    </div>
  </Teleport>
</template>

<style scoped>
.toast {
  position: fixed; bottom: 32px; left: 50%; transform: translateX(-50%);
  padding: 10px 24px; border-radius: 999px;
  background: var(--ink); color: var(--bg);
  font-family: var(--font-ui); font-size: 13px; letter-spacing: 0.5px;
  z-index: 200; white-space: nowrap;
  box-shadow: var(--shadow);
}
</style>
