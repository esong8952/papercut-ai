<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import gsap from 'gsap'
import { useLabStore } from '@/stores/lab'
import type { SlotId } from '@/core/pattern-data'
import { SLOT_NAMES, unitById } from '@/core/pattern-data'

const lab = useLabStore()
const svgRef = ref<SVGSVGElement>()

/** 实物团花按直径 30cm 估算：px → cm 换算系数（外圈直径 468px） */
const PX_TO_CM = 30 / 468

const openPaths = computed(() => lab.render.paths.filter((p) => !p.clipped))
const clippedPaths = computed(() => lab.render.paths.filter((p) => p.clipped))

const caption = computed(() =>
  (['frame', 'mid', 'core'] as const)
    .map((s) => `〔${SLOT_NAMES[s]}〕${unitById(lab.state[s]).name}`)
    .join('　×　'),
)

/* 违例圈注：avoid 级评语涉及的圈层，用朱砂虚线圈出来 */
const VIO_R: Record<SlotId, number> = { frame: 215, mid: 174, core: 110 }

const violatedSlots = computed(() => {
  const set = new Set<SlotId>()
  for (const v of lab.verdicts) {
    if (v.level !== 'avoid') continue
    for (const s of v.slots ?? []) set.add(s)
  }
  return [...set]
})

/** 量测总刀程并写回 store（需要 DOM getTotalLength） */
function measure() {
  const el = svgRef.value
  if (!el) return
  let total = 0
  el.querySelectorAll('path').forEach((p) => {
    try {
      total += p.getTotalLength()
    } catch {
      /* 空路径忽略 */
    }
  })
  lab.measuredLenCm = Math.round(total * PX_TO_CM)
}

/** 刻制动画：白纸落刀，线条依次走出来 */
function carve() {
  const el = svgRef.value
  if (!el) return
  const paths = Array.from(el.querySelectorAll('path'))
  gsap.killTweensOf(paths)
  gsap.fromTo(
    paths,
    { opacity: 0 },
    { opacity: 1, duration: 0.5, stagger: 0.006, ease: 'power1.out', clearProps: 'opacity' },
  )
}

watch(
  () => lab.state,
  async () => {
    await nextTick()
    measure()
    carve()
  },
  { deep: true },
)

onMounted(async () => {
  await nextTick()
  measure()
  carve()
})
</script>

<template>
  <section class="preview-panel">
    <div class="paper">
      <svg
        ref="svgRef"
        :viewBox="`0 0 ${lab.render.size} ${lab.render.size}`"
        role="img"
        aria-label="团花纹样预览"
      >
        <defs>
          <clipPath id="field-clip">
            <circle :cx="lab.render.center" :cy="lab.render.center" :r="lab.render.clipRadius" />
          </clipPath>
        </defs>
        <g fill="none" stroke="var(--ink)" stroke-linecap="round" stroke-linejoin="round">
          <path
            v-for="(p, i) in openPaths" :key="`o${i}`"
            :d="p.d" :stroke-width="p.sw" :transform="p.transform"
          />
          <g clip-path="url(#field-clip)">
            <path
              v-for="(p, i) in clippedPaths" :key="`c${i}`"
              :d="p.d" :stroke-width="p.sw" :transform="p.transform"
            />
          </g>
        </g>
        <!-- 违例红笔圈注（circle/rect/text 不参与刻制动画与量测） -->
        <g v-if="violatedSlots.length" class="vio-layer" aria-label="语法违例圈注">
          <circle
            v-for="s in violatedSlots" :key="s"
            class="vio"
            :cx="lab.render.center" :cy="lab.render.center" :r="VIO_R[s]"
          />
          <g class="seal" transform="translate(418 12)">
            <rect width="26" height="26" />
            <text x="13" y="18.5">忌</text>
          </g>
        </g>
      </svg>
    </div>
    <p class="caption">{{ caption }}</p>
    <p class="caption-en">SANCAI COMPOSITION · 三才式团花</p>
  </section>
</template>

<style scoped>
.preview-panel { display: flex; flex-direction: column; align-items: center; }
.paper {
  width: 100%;
  max-width: 520px;
  aspect-ratio: 1;
  background: var(--bg-card);
  border: 1px solid var(--ink-4);
  padding: 20px;
  box-shadow: 0 10px 40px rgba(22, 21, 17, 0.06);
}
.paper svg { width: 100%; height: 100%; display: block; }
.caption { margin-top: 18px; font-family: var(--font-cn); font-size: 14.5px; letter-spacing: 2px; color: var(--ink); }
.caption-en { margin-top: 4px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 3px; color: var(--ink-3); text-transform: uppercase; }

/* 判定层专用朱砂：违例圈注呼吸闪烁 */
.vio { fill: none; stroke: var(--red); stroke-width: 3; stroke-dasharray: 6 8; animation: vio-breathe 2s ease-in-out infinite; }
@keyframes vio-breathe {
  0%, 100% { opacity: 0.35; }
  50% { opacity: 0.7; }
}
.seal rect { fill: var(--red); }
.seal text { fill: #fff; font-family: var(--font-cn); font-size: 16px; text-anchor: middle; }
</style>
