<script setup lang="ts">
/**
 * 冲击力版首页原型（/stage）：暗场展厅 + 滚动叙事。
 * 叙事线：传承人一句话 → 三道规矩逐层点亮（外框/中圈/主体）→ 规矩会失传 → 写成语法 → 进入实验室。
 * 全部复用现有资产：纹样渲染器（renderPattern）+ GSAP/ScrollTrigger + 规则表里的传承人评语。
 */
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { CLASSICS, type LabState } from '@/core/pattern-data'
import { renderPattern, type LayerId, type PathSpec } from '@/core/pattern-renderer'

gsap.registerPlugin(ScrollTrigger)

const router = useRouter()
const stageRef = ref<HTMLElement>()
const svgRef = ref<SVGSVGElement>()

/** 当前聚焦的圈层：空串 = 全部点亮 */
const focus = ref<'' | LayerId>('')

const state: LabState = { frame: CLASSICS[0][0], mid: CLASSICS[0][1], core: CLASSICS[0][2] }
const render = computed(() => renderPattern(state))

const LAYERS: LayerId[] = ['frame', 'mid', 'core']
const layered = computed(() => {
  const groups: Record<LayerId, PathSpec[]> = { frame: [], mid: [], core: [] }
  for (const p of render.value.paths) {
    if (!p.clipped) groups[p.layer ?? 'core'].push(p)
  }
  return groups
})
const clipped = computed(() => render.value.paths.filter((p) => p.clipped))

/** 三道规矩：评语取自规则表（传承人口述），与实验室评判同源 */
const CHAPTERS: { layer: LayerId; no: string; slot: string; unit: string; quote: string; note: string }[] = [
  {
    layer: 'frame',
    no: '第一道规矩',
    slot: '外框',
    unit: '锯齿纹',
    quote: '锯齿收边，刀口最利落，老样子十有八九用它压外圈。',
    note: '外框压住整幅的边。刀口最利落的锯齿纹，是老样子里的常客。',
  },
  {
    layer: 'mid',
    no: '第二道规矩',
    slot: '中圈',
    unit: '月牙纹',
    quote: '月牙抱心，一道弧线弯过来，整幅就活了。',
    note: '中圈承接内外。一道弧线弯得对不对，决定整幅有没有神。',
  },
  {
    layer: 'core',
    no: '第三道规矩',
    slot: '主体',
    unit: '田字纹',
    quote: '田字打底最见功夫，细密通透，全在刀上。',
    note: '主体最见功夫。细密通透与否，全看刀走得稳不稳。',
  },
]

const reduced =
  typeof window !== 'undefined' &&
  window.matchMedia('(prefers-reduced-motion: reduce)').matches

let ctx: gsap.Context | null = null

onMounted(() => {
  const root = stageRef.value
  const svg = svgRef.value
  if (!root || !svg) return

  /* 窗口被遮挡或切到后台时 rAF 会被节流，GSAP 默认的 lagSmoothing 会把动画压成爬行。
     开场动画应当按真实时间走完（答辩切窗口、投影场景），故本页关闭，卸载时恢复默认。 */
  gsap.ticker.lagSmoothing(0)

  ctx = gsap.context(() => {
    const groups = LAYERS
      .map((layer) => ({
        layer,
        paths: Array.from(svg.querySelectorAll<SVGPathElement>(`[data-layer="${layer}"] path`)),
      }))
      .filter((g) => g.paths.length > 0)
    const all = groups.flatMap((g) => g.paths)

    if (!reduced) {
      /* 刻制开场：按圈层串行，描边逐条画出（外框 → 中圈 → 主体） */
      all.forEach((p) => p.setAttribute('pathLength', '100'))
      gsap.set(all, { strokeDasharray: 100, strokeDashoffset: 100 })
      const tl = gsap.timeline({ delay: 0.25 })
      groups.forEach((g, i) => {
        tl.to(
          g.paths,
          { strokeDashoffset: 0, duration: 1.2, stagger: 0.008, ease: 'power2.inOut' },
          i * 0.5,
        )
      })
      tl.from('.st-line > span', { yPercent: 110, duration: 0.9, stagger: 0.09, ease: 'power3.out' }, 0.35)
      tl.from('.st-fade', { opacity: 0, y: 16, duration: 0.7, stagger: 0.08, ease: 'power2.out' }, 0.95)
    }

    /* 滚动叙事：进入某一章时只点亮对应圈层，其余压暗；离开章节全部点亮 */
    root.querySelectorAll<HTMLElement>('.st-chapter').forEach((el) => {
      const layer = el.dataset.layer as LayerId
      ScrollTrigger.create({
        trigger: el,
        start: 'top 62%',
        end: 'bottom 38%',
        onEnter: () => (focus.value = layer),
        onEnterBack: () => (focus.value = layer),
        onLeave: () => (focus.value = ''),
        onLeaveBack: () => (focus.value = ''),
      })
    })
  }, root)
})

onUnmounted(() => {
  ctx?.revert()
  gsap.ticker.lagSmoothing(500, 33)
})

function goStory() {
  location.href = import.meta.env.BASE_URL + 'story/'
}
</script>

<template>
  <div ref="stageRef" class="stage" :data-focus="focus">
    <nav class="st-nav" aria-label="站点导航">
      <span class="st-brand">乐清细纹刻纸</span>
      <div class="st-links">
        <button @click="router.push('/lab')">实验室</button>
        <button @click="router.push('/repaint')">AI 转绘</button>
        <button @click="router.push('/compare')">成果对比</button>
        <button @click="router.push('/about')">关于</button>
      </div>
    </nav>

    <div class="st-wrap">
      <!-- 主视觉：整页常驻，章节滚动时切换点亮哪一圈层 -->
      <div class="st-visual">
        <div class="st-pattern" aria-hidden="true">
          <svg ref="svgRef" :viewBox="`0 0 ${render.size} ${render.size}`">
            <defs>
              <clipPath id="stage-field-clip">
                <circle :cx="render.center" :cy="render.center" :r="render.clipRadius" />
              </clipPath>
            </defs>
            <g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">
              <g v-for="layer in LAYERS" :key="layer" :data-layer="layer">
                <path
                  v-for="(p, i) in layered[layer]"
                  :key="`${layer}${i}`"
                  :d="p.d"
                  :stroke-width="p.sw"
                  :transform="p.transform"
                />
                <g v-if="layer === 'core'" clip-path="url(#stage-field-clip)">
                  <path
                    v-for="(p, i) in clipped"
                    :key="`c${i}`"
                    :d="p.d"
                    :stroke-width="p.sw"
                    :transform="p.transform"
                  />
                </g>
              </g>
            </g>
          </svg>
        </div>
      </div>

      <!-- 叙事：引子 → 三道规矩 → 转折 -->
      <div class="st-story">
        <section class="st-hero">
          <p class="st-quote st-fade">「老样子十有八九用它压外圈。」</p>
          <p class="st-quote-by st-fade">传承人口述 · 规则表 v0.2</p>
          <h1 class="st-title">
            <span class="st-line"><span>规矩不在纸上</span></span>
            <span class="st-line"><span>在刀上</span></span>
          </h1>
          <p class="st-sub st-fade">
            一张团花，三道规矩：外框、中圈、主体。错一步，就是另一张纸。
          </p>
          <div class="st-cta st-fade">
            <button class="st-btn primary" @click="router.push('/lab')">进入实验室</button>
            <button class="st-btn" @click="goStory">听传承人讲</button>
          </div>
        </section>

        <section
          v-for="c in CHAPTERS"
          :key="c.layer"
          class="st-chapter"
          :data-layer="c.layer"
        >
          <p class="st-no">{{ c.no }}</p>
          <h2 class="st-chapter-title">{{ c.slot }} · {{ c.unit }}</h2>
          <blockquote class="st-chapter-quote">「{{ c.quote }}」</blockquote>
          <p class="st-chapter-note">{{ c.note }}</p>
        </section>

        <section class="st-turn">
          <h2 class="st-turn-title">
            <span class="st-line"><span>规矩是口传的</span></span>
            <span class="st-line"><span>纸会烂，刀会钝，人会走</span></span>
          </h2>
          <p class="st-turn-body">
            我们把这套规矩写成了可计算的语法，让 AI 先学会规矩，再动刀。
          </p>
          <div class="st-cta">
            <button class="st-btn primary" @click="router.push('/lab')">进入实验室</button>
            <button class="st-btn" @click="router.push('/about')">了解项目</button>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* 暗场：首页固定为暗色舞台（其余页面是浅色），取值与站点的暗色主题一致 */
.stage {
  --st-bg: #0E0F11;
  --st-fg: #E8EAED;
  --st-muted: #A0A6AE;
  --st-line: rgba(232, 234, 237, 0.12);
  --st-red: #E0563C;
  background: var(--st-bg);
  color: var(--st-fg);
}

.st-nav {
  position: fixed; top: 0; left: 0; right: 0; z-index: 50;
  height: 64px; padding: 0 32px;
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid var(--st-line);
  background: rgba(14, 15, 17, 0.72);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
}
.st-brand { font-size: 15px; font-weight: 600; letter-spacing: 0.02em; }
.st-links { display: flex; gap: 4px; }
.st-links button {
  height: 32px; padding: 0 12px;
  font-family: inherit; font-size: 13px; color: var(--st-muted);
  background: none; border: none; border-radius: 2px; cursor: pointer;
  transition: color 0.2s ease;
}
.st-links button:hover { color: var(--st-fg); }

/* 主视觉常驻左栏，叙事在右栏滚动 */
.st-wrap {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  max-width: 1440px;
  margin: 0 auto;
}
.st-visual {
  position: sticky; top: 64px;
  height: calc(100dvh - 64px);
  display: grid; place-items: center;
  padding: 32px;
}
.st-pattern {
  color: var(--st-red);
  width: min(100%, 72dvh);
  filter: drop-shadow(0 0 5px rgba(224, 86, 60, 0.62)) drop-shadow(0 0 22px rgba(224, 86, 60, 0.38))
    drop-shadow(0 0 60px rgba(224, 86, 60, 0.18));
}
.st-pattern svg { width: 100%; height: auto; display: block; }
/* 章节聚焦：只点亮当前圈层，其余压暗 */
.st-pattern [data-layer] { transition: opacity 0.6s ease; }
.stage[data-focus='frame'] [data-layer='mid'],
.stage[data-focus='frame'] [data-layer='core'],
.stage[data-focus='mid'] [data-layer='frame'],
.stage[data-focus='mid'] [data-layer='core'],
.stage[data-focus='core'] [data-layer='frame'],
.stage[data-focus='core'] [data-layer='mid'] { opacity: 0.14; }

.st-story { padding: 0 32px; }
.st-hero, .st-chapter, .st-turn {
  min-height: 100dvh;
  display: flex; flex-direction: column; justify-content: center;
  padding: 96px 0 64px;
}
.st-chapter, .st-turn { border-top: 1px solid var(--st-line); }

/* 引子：先让人听见传承人的声音 */
.st-quote {
  font-size: 20px; line-height: 1.6; color: var(--st-fg);
  letter-spacing: 0.01em;
}
.st-quote-by {
  margin-top: 8px;
  font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.14em;
  text-transform: uppercase; color: var(--st-muted);
}
.st-title {
  margin-top: 32px;
  font-family: var(--font-sans);
  font-size: clamp(44px, 6.4vw, 96px);
  line-height: 1.06; font-weight: 700; letter-spacing: -0.01em;
}
.st-line { display: block; overflow: hidden; }
.st-line > span { display: block; }
.st-sub {
  margin-top: 24px; max-width: 30em;
  font-size: 17px; line-height: 1.7; color: var(--st-muted);
}
.st-cta { margin-top: 32px; display: flex; gap: 12px; flex-wrap: wrap; }
.st-btn {
  height: 44px; padding: 0 24px;
  font-family: inherit; font-size: 14px; color: var(--st-fg);
  background: none; border: 1px solid var(--st-line); border-radius: 2px;
  cursor: pointer;
  transition: border-color 0.2s ease, background-color 0.2s ease, color 0.2s ease;
}
.st-btn:hover { border-color: var(--st-fg); }
.st-btn.primary { background: var(--st-fg); color: var(--st-bg); border-color: var(--st-fg); }
.st-btn.primary:hover { opacity: 0.9; }

/* 三道规矩 */
.st-no {
  font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.14em;
  text-transform: uppercase; color: var(--st-muted);
}
.st-chapter-title {
  margin-top: 16px;
  font-size: clamp(32px, 4.2vw, 60px); line-height: 1.1; font-weight: 700;
}
.st-chapter-quote {
  margin-top: 24px; max-width: 26em;
  font-size: 22px; line-height: 1.65; color: var(--st-fg);
}
.st-chapter-note {
  margin-top: 16px; max-width: 30em;
  font-size: 16px; line-height: 1.7; color: var(--st-muted);
}

/* 转折 */
.st-turn-title {
  font-size: clamp(34px, 4.6vw, 68px); line-height: 1.12; font-weight: 700;
}
.st-turn-body {
  margin-top: 24px; max-width: 28em;
  font-size: 18px; line-height: 1.7; color: var(--st-muted);
}

@media (max-width: 900px) {
  .st-wrap { grid-template-columns: 1fr; }
  .st-visual {
    position: sticky; top: 56px; z-index: 2;
    height: 40dvh; padding: 16px 20px;
    background: var(--st-bg);
  }
  .st-pattern { width: min(100%, 34dvh); }
  .st-story { padding: 0 20px; }
  .st-hero, .st-chapter, .st-turn { min-height: 70dvh; padding: 40px 0 48px; }
  .st-quote { font-size: 17px; }
  .st-chapter-quote { font-size: 18px; }
  .st-nav { padding: 0 20px; }
  .st-links button { padding: 0 8px; font-size: 12px; }
}
</style>
