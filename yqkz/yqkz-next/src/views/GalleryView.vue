<script setup lang="ts">
import { ref, onMounted } from "vue"
import { useI18n } from "vue-i18n"
import { useGalleryStore } from "@/stores/gallery"
import StrokeReveal from "@/components/gallery/StrokeReveal.vue"
import MagnifierLens from "@/components/gallery/MagnifierLens.vue"
import gsap from "gsap"

const { t } = useI18n()
const gallery = useGalleryStore()
const showReveal = ref(false)
const showMagnifier = ref(false)
const revealSpeed = ref(1)
const isRevealing = ref(false)

onMounted(async () => { await gallery.loadWorks(); animateIn() })

function animateIn() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return
  gsap.fromTo(".gallery-main-inner", { autoAlpha: 0, x: 20 }, { autoAlpha: 1, x: 0, duration: 0.5, ease: "power2.out" })
}

async function goTo(index: number) {
  if (gallery.isAnimating) return
  gallery.isAnimating = true; showReveal.value = false; showMagnifier.value = false
  await gsap.to(".gallery-main-inner", { autoAlpha: 0, x: -16, duration: 0.18 })
  gallery.goTo(index)
  await gsap.fromTo(".gallery-main-inner", { autoAlpha: 0, x: 16 }, { autoAlpha: 1, x: 0, duration: 0.35, ease: "power2.out" })
  gallery.isAnimating = false
}

function prev() { if (gallery.hasPrev) goTo(gallery.currentIndex - 1) }
function next() { if (gallery.hasNext) goTo(gallery.currentIndex + 1) }
function toggleReveal() { showReveal.value = !showReveal.value; showMagnifier.value = false }
function toggleMagnifier() { showMagnifier.value = !showMagnifier.value; showReveal.value = false }
function onRevealComplete() { isRevealing.value = false }

function onKeydown(e: KeyboardEvent) {
  if (e.key === "ArrowLeft") prev()
  else if (e.key === "ArrowRight") next()
  else if (e.key === "Escape") { gallery.lightboxOpen = false; showReveal.value = false; showMagnifier.value = false }
  else if (e.key === "d" || e.key === "D") toggleReveal()
  else if (e.key === "m" || e.key === "M") toggleMagnifier()
}

onMounted(() => window.addEventListener("keydown", onKeydown))
</script>



<template>
  <div class="page-gallery">
    <div v-if="gallery.isLoading" class="gallery-loading" aria-busy="true">
      <p>Loading works...</p>
    </div>
    <template v-else-if="gallery.works.length > 0">
      <div class="gallery-main">
        <button class="gallery-arrow left" :class="{ disabled: !gallery.hasPrev }" @click="prev" :aria-label="t('gallery.prev')">←</button>
        <div class="gallery-main-inner" @click="gallery.lightboxOpen = true">
          <div class="gallery-img-wrap" v-html="gallery.currentWork.svgString" />
          <div class="gallery-info">
            <div class="gi-title">{{ gallery.currentWork.title }}</div>
            <div class="gi-category">{{ gallery.currentWork.category }}</div>
            <div class="gi-desc">{{ gallery.currentWork.desc }}</div>
          </div>
        </div>
        <button class="gallery-arrow right" :class="{ disabled: !gallery.hasNext }" @click="next" :aria-label="t('gallery.next')">→</button>
      </div>
      <div class="gallery-thumbs">
        <button
          v-for="(work, i) in gallery.works" :key="work.id"
          class="gallery-thumb" :class="{ active: i === gallery.currentIndex }"
          @click="goTo(i)" :aria-label="`${work.title}`" v-html="work.thumbSvg"
        />
      </div>
    </template>
    <div v-else class="gallery-empty">
      <p>No works loaded</p>
    </div>

    <!-- Lightbox -->
    <Teleport to="body">
      <div
        v-if="gallery.lightboxOpen"
        class="lightbox"
        @click="gallery.lightboxOpen = false"
        role="dialog"
        aria-label="Lightbox"
      >
        <div class="lightbox-inner" v-html="gallery.currentWork.svgString" />
        <span class="lightbox-counter">{{ t('gallery.counter', { current: gallery.currentIndex + 1, total: gallery.totalWorks }) }}</span>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.page-gallery { height: 100%; display: flex; flex-direction: column; background: var(--bg); }
.gallery-loading, .gallery-empty { flex: 1; display: flex; align-items: center; justify-content: center; color: var(--ink-3); font-family: var(--font-en); font-style: italic; }
.gallery-main { flex: 1; display: flex; align-items: center; justify-content: center; position: relative; overflow: hidden; padding: 0 64px; }
.gallery-main-inner { display: flex; align-items: center; gap: 48px; cursor: pointer; }
.gallery-img-wrap { max-width: 60vw; max-height: 60vh; border: 1px solid var(--sep); border-radius: 4px; padding: 16px; background: var(--bg-card); box-shadow: var(--shadow); transition: transform 0.3s var(--ease-out); }
.gallery-img-wrap:hover { transform: scale(1.02); }
.gallery-img-wrap :deep(svg) { max-width: 100%; max-height: 55vh; }
.gallery-info { max-width: 240px; }
.gi-title { font-family: var(--font-cn); font-size: calc(20px * var(--text-scale, 1)); font-weight: 600; color: var(--ink); letter-spacing: 2px; }
.gi-category { font-family: var(--font-ui); font-size: 10px; color: var(--accent); text-transform: uppercase; letter-spacing: 2px; margin-top: 6px; }
.gi-desc { font-family: var(--font-cn); font-size: calc(13px * var(--text-scale, 1)); color: var(--ink-2); line-height: 1.8; margin-top: 12px; }
.gallery-arrow { position: absolute; top: 50%; transform: translateY(-50%); width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; color: var(--ink-2); background: var(--bg-card); border: 1px solid var(--sep); cursor: pointer; transition: all 0.2s; z-index: 10; }
.gallery-arrow:hover { background: var(--accent-dim); border-color: var(--accent); }
.gallery-arrow.disabled { opacity: 0.2; pointer-events: none; }
.gallery-arrow.left { left: 16px; }
.gallery-arrow.right { right: 16px; }
.gallery-thumbs { height: 90px; display: flex; align-items: center; justify-content: center; gap: 10px; border-top: 1px solid var(--sep); padding: 0 16px; }
.gallery-thumb { width: 64px; height: 64px; border: 2px solid transparent; border-radius: 4px; cursor: pointer; transition: all 0.2s; overflow: hidden; background: var(--bg-card); padding: 4px; }
.gallery-thumb:hover { border-color: var(--accent); transform: scale(1.08); }
.gallery-thumb.active { border-color: var(--accent-d); transform: scale(1.12); }
.gallery-thumb :deep(svg) { width: 100%; height: 100%; }

.lightbox { position: fixed; inset: 0; z-index: 200; background: rgba(0,0,0,0.94); display: flex; flex-direction: column; align-items: center; justify-content: center; cursor: pointer; }
.lightbox-inner { max-width: 80vw; max-height: 75vh; }
.lightbox-inner :deep(svg) { max-width: 100%; max-height: 75vh; }
.lightbox-counter { position: absolute; bottom: 24px; font-family: var(--font-en); font-size: 12px; color: var(--ink-3); letter-spacing: 1px; }

@media (max-width: 768px) {
  .gallery-main { padding: 0 40px; }
  .gallery-main-inner { flex-direction: column; gap: 20px; }
  .gallery-info { max-width: 100%; text-align: center; }
  .gallery-img-wrap { max-width: 80vw; max-height: 45vh; }
}
</style>
