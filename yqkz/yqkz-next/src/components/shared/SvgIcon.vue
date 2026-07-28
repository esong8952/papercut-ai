<script setup lang="ts">
defineProps<{ name: string; size?: number }>()
</script>

<template>
  <i class="svg-icon" :data-icon="name" :style="{ width: (size || 24) + 'px', height: (size || 24) + 'px' }" aria-hidden="true" />
</template>

<style scoped>
.svg-icon {
  display: inline-block;
  /* Placeholder — actual icons via Phosphor Vue components */
}
</style>
