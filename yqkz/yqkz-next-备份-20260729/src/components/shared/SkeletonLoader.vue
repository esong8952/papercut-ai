<script setup lang="ts">
defineProps<{ width?: string; height?: string; rounded?: string }>()
</script>

<template>
  <div
    class="skeleton"
    :style="{ width: width || '100%', height: height || '16px', borderRadius: rounded || '4px' }"
    aria-hidden="true"
  />
</template>

<style scoped>
.skeleton {
  background: linear-gradient(90deg, var(--bg-2) 25%, var(--bg-3) 50%, var(--bg-2) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}
@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
@media (prefers-reduced-motion: reduce) {
  .skeleton { animation: none; }
}
</style>
