import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { GalleryWork } from '@/types/work'

export const useGalleryStore = defineStore('gallery', () => {
  const works = ref<GalleryWork[]>([])
  const currentIndex = ref(0)
  const lightboxOpen = ref(false)
  const isLoading = ref(false)
  const isAnimating = ref(false)

  const currentWork = computed(() => works.value[currentIndex.value] || works.value[0])
  const totalWorks = computed(() => works.value.length)
  const hasPrev = computed(() => currentIndex.value > 0)
  const hasNext = computed(() => currentIndex.value < works.value.length - 1)

  async function loadWorks() {
    if (works.value.length > 0) return
    isLoading.value = true
    try {
      const mod = await import('@/data/gallery-works.json'); const data = mod.default || mod
      works.value = Array.isArray(data) ? data : (data.default || [])
    } finally {
      isLoading.value = false
    }
  }

  function goTo(index: number) {
    if (index >= 0 && index < works.value.length) {
      currentIndex.value = index
    }
  }

  function prev() { if (hasPrev.value) currentIndex.value-- }
  function next() { if (hasNext.value) currentIndex.value++ }

  return { works, currentIndex, lightboxOpen, isLoading, isAnimating, currentWork, totalWorks, hasPrev, hasNext, loadWorks, goTo, prev, next }
})
