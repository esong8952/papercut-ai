import { onBeforeUnmount, onMounted, ref, type Ref } from 'vue'

/**
 * 进入视口一次性触发：数字滚动、落章、描边动画等"到场才演"的效果共用
 */
export function useInView(target: Ref<HTMLElement | null>, threshold = 0.35) {
  const inView = ref(false)
  let io: IntersectionObserver | null = null

  onMounted(() => {
    const el = target.value
    if (!el || typeof IntersectionObserver === 'undefined') {
      inView.value = true
      return
    }
    io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          inView.value = true
          io?.disconnect()
          io = null
        }
      },
      { threshold },
    )
    io.observe(el)
  })

  onBeforeUnmount(() => io?.disconnect())

  return inView
}