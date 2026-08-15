<script setup lang="ts">
import { computed, defineAsyncComponent, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import gsap from 'gsap'
import QRCode from 'qrcode'
import { useLabStore } from '@/stores/lab'
import type { SlotId } from '@/core/pattern-data'
import { SLOT_NAMES, unitById } from '@/core/pattern-data'
import type { LayerId, PathSpec } from '@/core/pattern-renderer'
import { toSvgString } from '@/core/pattern-renderer'
import { carveSound } from '@/core/carve-sound'

// 立体预览整条 three 链路懒加载，不开就不进主包
const Pattern3D = defineAsyncComponent(() => import('@/components/ar/Pattern3D.vue'))
// 明信片工坊只在点开时才排版出图，同样不占主包
const PostcardDialog = defineAsyncComponent(() => import('@/components/lab/PostcardDialog.vue'))

const lab = useLabStore()
const svgRef = ref<SVGSVGElement>()

/** 透光模式：暗底 + 发光描边，模拟刻纸透光镂空 */
const lightbox = ref(false)

/** 刻刀声：默认静音，开关记忆上次偏好；开启即重刻一次让声音立刻可感 */
const sound = ref(carveSound.loadPref())

function toggleSound() {
  sound.value = !sound.value
  carveSound.setEnabled(sound.value)
  if (sound.value) {
    carveSound.confirmTick()
    carve()
  }
}

/** 立体预览：描边三角化后的 3D 旋转展示（AR 方案 Phase 1） */
const solid = ref(false)
const solidSvg = computed(() => toSvgString(lab.render))

/* 扫码带走：把当前组合编进 /hand 链接，评委手机扫码全屏看 3D */
const qrOpen = ref(false)
const qrCanvas = ref<HTMLCanvasElement>()
const handUrl = computed(() => {
  const { frame, mid, core } = lab.state
  return `${location.origin}${location.pathname}#/hand?f=${frame}&m=${mid}&c=${core}`
})
/** localhost 地址手机扫了也打不开，弹层内给出局域网提示 */
const isLocalhost = ['localhost', '127.0.0.1'].includes(location.hostname)

/* 明信片工坊：实物明信片 + 扫码进实景 AR */
const pcOpen = ref(false)

async function openQr() {
  qrOpen.value = true
  await nextTick()
  if (!qrCanvas.value) return
  await QRCode.toCanvas(qrCanvas.value, handUrl.value, {
    width: 440, // 2x 尺寸绘制，CSS 缩回 220 保证高分屏扫码清晰
    margin: 1,
    color: { dark: '#161511', light: '#F4F3ED' },
  })
}

/** 实物团花按直径 30cm 估算：px → cm 换算系数（外圈直径 468px） */
const PX_TO_CM = 30 / 468

const LAYERS: LayerId[] = ['frame', 'mid', 'core']

/** 非裁剪路径按圈层分组（裁剪底纹归主体圈层组内渲染） */
const layeredOpen = computed(() => {
  const groups: Record<LayerId, PathSpec[]> = { frame: [], mid: [], core: [] }
  for (const p of lab.render.paths) {
    if (!p.clipped) groups[p.layer ?? 'core'].push(p)
  }
  return groups
})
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

/* 进站开场：首次进实验室慢刻一幅，分层揭示 + 小字幕（sessionStorage 记一次） */
const OPENING_KEY = 'yqkz-opening-played'
const reduced =
  typeof window !== 'undefined' &&
  window.matchMedia('(prefers-reduced-motion: reduce)').matches
const opening = ref(
  !reduced && typeof sessionStorage !== 'undefined' && !sessionStorage.getItem(OPENING_KEY),
)
const carveCaption = ref('')

function endOpening() {
  if (typeof sessionStorage !== 'undefined') sessionStorage.setItem(OPENING_KEY, '1')
  opening.value = false
  carveCaption.value = ''
}

function skipOpening() {
  if (!opening.value) return
  carveTl?.progress(1, false)
  carveSound.stop() // progress(1) 会补触发各层 call，把堆叠的音段一并掐掉
}

/** 刻制动画：白纸落刀，按圈层串行——外框刻完→中圈→主体，组内保留错峰 */
let carveTl: gsap.core.Timeline | null = null

function carve(slow = false) {
  const el = svgRef.value
  if (!el) return
  carveTl?.kill()
  carveSound.stop()
  const groups = LAYERS
    .map((layer) => ({ layer, paths: Array.from(el.querySelectorAll(`[data-layer="${layer}"] path`)) }))
    .filter((g) => g.paths.length > 0)
  // 先全部隐藏，避免后续圈层在前序组动画期间提前可见
  gsap.set(groups.flatMap((g) => g.paths), { opacity: 0 })
  carveTl = gsap.timeline({ onComplete: () => { if (slow) endOpening() } })
  if (slow) carveTl.delay(0.5) // 等装裱边框与四角朱砂十字先落
  for (const g of groups) {
    /* 本层刻制总时长 = 单条时值 + 错峰累计，音段与动画同宽 */
    const gDur = (slow ? 1.0 : 0.4) + (slow ? 0.02 : 0.006) * (g.paths.length - 1)
    if (slow) {
      carveTl.call(() => {
        carveCaption.value = `${SLOT_NAMES[g.layer]} · ${unitById(lab.state[g.layer]).name}`
      })
    }
    carveTl.call(() => carveSound.carveBurst(gDur))
    carveTl.to(g.paths, {
      opacity: 1,
      duration: slow ? 1.0 : 0.4,
      stagger: slow ? 0.02 : 0.006,
      ease: 'power1.out',
      clearProps: 'opacity',
    }, '>')
  }
}

watch(
  () => [lab.state.frame, lab.state.mid, lab.state.core],
  async () => {
    if (opening.value) endOpening() // 开场未放完就动手，直接进入操作态
    await nextTick()
    measure()
    carve()
  },
)

onMounted(async () => {
  await nextTick()
  measure()
  carve(opening.value)
})

onUnmounted(() => {
  carveTl?.kill()
  carveSound.stop()
})
</script>

<template>
  <section class="preview-panel">
    <div class="paper" :class="{ lightbox, opening }" @click="skipOpening">
      <!-- 品牌符号：装裱边框 + 四角朱砂十字 -->
      <span class="mount-frame" aria-hidden="true">
        <i v-for="n in 4" :key="n" class="cross" />
      </span>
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
        <g class="pattern-ink" fill="none" stroke="var(--ink)" stroke-linecap="round" stroke-linejoin="round">
          <g v-for="layer in LAYERS" :key="layer" :data-layer="layer">
            <path
              v-for="(p, i) in layeredOpen[layer]" :key="`${layer}${i}`"
              :d="p.d" :stroke-width="p.sw" :transform="p.transform"
            />
            <g v-if="layer === 'core'" clip-path="url(#field-clip)">
              <path
                v-for="(p, i) in clippedPaths" :key="`c${i}`"
                :d="p.d" :stroke-width="p.sw" :transform="p.transform"
              />
            </g>
          </g>
        </g>
        <!-- 违例红笔圈注（circle/rect/text 不参与刻制动画与量测）：key 携带代数，换组合重放笔顺 -->
        <g v-if="violatedSlots.length" class="vio-layer" aria-label="语法违例圈注">
          <circle
            v-for="(s, i) in violatedSlots" :key="`${s}-${lab.verdictGen}`"
            class="vio"
            :style="{ '--vd': `${i * 0.25}s` }"
            pathLength="100"
            :cx="lab.render.center" :cy="lab.render.center" :r="VIO_R[s]"
            :transform="`rotate(-80 ${lab.render.center} ${lab.render.center})`"
          />
          <g class="seal" :key="`seal-${lab.verdictGen}`" transform="translate(418 12)">
            <rect width="26" height="26" />
            <text x="13" y="18.5">忌</text>
          </g>
        </g>
      </svg>
      <!-- 开场字幕：每刻完一层报一行（数据层靛蓝 mono） -->
      <Transition name="cap">
        <p v-if="carveCaption" :key="carveCaption" class="carve-caption">{{ carveCaption }}</p>
      </Transition>
      <p v-if="opening" class="skip-hint">点击跳过</p>
      <!-- 立体预览覆盖层：2D svg 保持挂载（量测/刻制动画依赖 DOM） -->
      <Pattern3D v-if="solid" :svg-string="solidSvg" :lightbox="lightbox" />
    </div>
    <p class="caption">{{ caption }}</p>
    <p class="caption-en">SANCAI COMPOSITION · 三才式团花</p>
    <!-- 展示类操作：透光 / 立体 / 刻刀声，同属靛蓝描边风格 -->
    <div class="view-toggles">
      <button class="lb-toggle" :class="{ on: lightbox }" @click="lightbox = !lightbox">
        {{ lightbox ? '关闭透光' : '透光模式' }}
      </button>
      <button class="lb-toggle" :class="{ on: solid }" @click="solid = !solid">
        {{ solid ? '返回平面' : '立体预览' }}
      </button>
      <button
        class="lb-toggle" :class="{ on: sound }"
        :aria-pressed="sound" aria-label="刻刀声演示开关"
        @click="toggleSound"
      >
        {{ sound ? '关闭刀声' : '刻刀声' }}
      </button>
      <button class="lb-toggle" @click="openQr">扫码带走</button>
      <button class="lb-toggle" @click="pcOpen = true">明信片 · AR</button>
    </div>

    <!-- 明信片工坊：出可印刷实物，扫正面进实景观纹 -->
    <PostcardDialog v-if="pcOpen" :open="pcOpen" @close="pcOpen = false" />

    <!-- 扫码带走弹层：手机扫码全屏看当前组合的 3D -->
    <Teleport to="body">
      <Transition name="qr">
        <div v-if="qrOpen" class="qr-mask" @click.self="qrOpen = false">
          <section class="qr-card" role="dialog" aria-label="扫码带走">
            <span v-for="n in 4" :key="n" class="qr-cross" :class="`q${n}`" aria-hidden="true"></span>
            <h2 class="qr-title">掌上观纹</h2>
            <p class="qr-sub">手机扫码 · 把当前组合的立体纹样带走</p>
            <canvas ref="qrCanvas" class="qr-code"></canvas>
            <p class="qr-caption">{{ caption }}</p>
            <p v-if="isLocalhost" class="qr-warn">
              当前为 localhost 地址，手机无法访问——请用启动窗口里的 Network 局域网地址打开本站后再扫码
            </p>
            <p class="qr-foot">点击空白处关闭</p>
          </section>
        </div>
      </Transition>
    </Teleport>
  </section>
</template>

<style scoped>
.preview-panel { display: flex; flex-direction: column; align-items: center; }
.paper {
  position: relative;
  width: 100%;
  max-width: 520px;
  aspect-ratio: 1;
  background: var(--bg-card);
  border: 1px solid var(--ink-4);
  padding: 20px;
  box-shadow: 0 10px 40px rgba(22, 21, 17, 0.06);
}
.paper svg { width: 100%; height: 100%; display: block; }

/* 装裱边框 + 四角朱砂十字（品牌符号，常驻；开场时先落；压在立体预览之上） */
.mount-frame { position: absolute; inset: 9px; border: 1px solid var(--ink-4); pointer-events: none; z-index: 2; }
.cross { position: absolute; width: 11px; height: 11px; }
.cross::before, .cross::after { content: ""; position: absolute; background: var(--red); }
.cross::before { left: 5px; top: 0; width: 1px; height: 11px; }
.cross::after { left: 0; top: 5px; width: 11px; height: 1px; }
.cross:nth-child(1) { left: -6px; top: -6px; }
.cross:nth-child(2) { right: -6px; top: -6px; }
.cross:nth-child(3) { left: -6px; bottom: -6px; }
.cross:nth-child(4) { right: -6px; bottom: -6px; }
.paper.opening { cursor: pointer; }
@media (prefers-reduced-motion: no-preference) {
  .paper.opening .mount-frame { animation: frame-in 0.5s var(--ease-out) both; }
}
@keyframes frame-in {
  from { opacity: 0; transform: scale(1.02); }
  to { opacity: 1; transform: scale(1); }
}

/* 开场字幕与跳过提示 */
.carve-caption { position: absolute; left: 18px; bottom: 14px; font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 2.5px; color: var(--accent); }
.cap-enter-active { transition: all 0.35s var(--ease-out); }
.cap-enter-from { opacity: 0; transform: translateY(5px); }
.cap-leave-active { transition: opacity 0.15s; }
.cap-leave-to { opacity: 0; }
.skip-hint { position: absolute; right: 18px; bottom: 14px; font-size: 10px; letter-spacing: 2px; color: var(--ink-3); }

/* 透光模式：暖黑衬底 + 暖白发光描边（透光新视觉，非 tokens 语义色） */
.paper.lightbox { background: #141210; border-color: #2a2620; }
.paper.lightbox svg { filter: drop-shadow(0 0 4px rgba(255, 236, 200, 0.55)) drop-shadow(0 0 14px rgba(255, 214, 150, 0.3)); }
.paper.lightbox .pattern-ink { stroke: #fff4e0; /* 暖白透光描边 */ }

.view-toggles { margin-top: 14px; display: flex; gap: 10px; }
.lb-toggle { padding: 8px 26px; font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 3px; color: var(--accent); background: transparent; border: 1px solid var(--accent); cursor: pointer; transition: all 0.25s var(--ease-out); }
.lb-toggle:hover, .lb-toggle.on { background: var(--accent); color: var(--bg); }
.caption { margin-top: 18px; font-family: var(--font-cn); font-size: 14.5px; letter-spacing: 2px; color: var(--ink); }
.caption-en { margin-top: 4px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 3px; color: var(--ink-3); text-transform: uppercase; }

/* 判定层专用朱砂：违例圈注按笔顺画出（红笔圈错题），画完转入呼吸闪烁 */
.vio { fill: none; stroke: var(--red); stroke-width: 3; stroke-linecap: round; stroke-dasharray: 100; stroke-dashoffset: 0; }
@media (prefers-reduced-motion: no-preference) {
  .vio {
    animation:
      vio-draw 0.6s var(--ease-out) var(--vd, 0s) both,
      vio-breathe 2s ease-in-out calc(var(--vd, 0s) + 0.9s) infinite;
  }
}
@keyframes vio-draw {
  from { stroke-dashoffset: 100; }
  to { stroke-dashoffset: 0; }
}
@keyframes vio-breathe {
  0%, 100% { opacity: 0.4; }
  50% { opacity: 0.75; }
}
/* 圈完延迟一拍，右上角小「忌」章弹出 */
.seal rect { fill: var(--red); }
.seal text { fill: #fff; font-family: var(--font-cn); font-size: 16px; text-anchor: middle; }
@media (prefers-reduced-motion: no-preference) {
  .seal { transform-box: fill-box; transform-origin: center; animation: seal-pop 0.35s var(--ease-spring) 0.8s both; }
}
@keyframes seal-pop {
  0% { opacity: 0; scale: 1.6; rotate: -8deg; }
  100% { opacity: 1; scale: 1; rotate: 0deg; }
}
/* 扫码带走弹层：装裱风卡片 + 四角朱砂十字（品牌符号） */
.qr-mask { position: fixed; inset: 0; z-index: 400; background: rgba(26, 24, 22, 0.35); display: grid; place-items: center; }
.qr-card { position: relative; width: min(340px, calc(100vw - 48px)); border: 1px solid var(--ink-4); background: var(--bg-card); padding: 26px 24px 18px; text-align: center; box-shadow: 0 10px 40px rgba(22, 21, 17, 0.12); }
.qr-cross { position: absolute; width: 9px; height: 9px; }
.qr-cross::before, .qr-cross::after { content: ""; position: absolute; background: var(--red); }
.qr-cross::before { left: 4px; top: 0; width: 1px; height: 9px; }
.qr-cross::after { left: 0; top: 4px; width: 9px; height: 1px; }
.qr-cross.q1 { left: -5px; top: -5px; }
.qr-cross.q2 { right: -5px; top: -5px; }
.qr-cross.q3 { left: -5px; bottom: -5px; }
.qr-cross.q4 { right: -5px; bottom: -5px; }
.qr-title { font-family: var(--font-cn); font-size: 15px; letter-spacing: 6px; text-indent: 6px; color: var(--ink); font-weight: 500; }
.qr-sub { margin-top: 6px; font-size: 11px; letter-spacing: 2px; color: var(--ink-3); }
.qr-code { display: block; margin: 16px auto 0; width: 220px; height: 220px; border: 1px solid var(--ink-4); }
.qr-caption { margin-top: 12px; font-family: var(--font-cn); font-size: 11.5px; letter-spacing: 1px; color: var(--ink-2); }
.qr-warn { margin-top: 10px; padding: 8px 10px; border: 1px dashed var(--red); font-size: 10.5px; letter-spacing: 1px; line-height: 1.7; color: var(--red); text-align: left; }
.qr-foot { margin-top: 12px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 2px; color: var(--ink-3); }
.qr-enter-active, .qr-leave-active { transition: opacity 0.2s ease; }
.qr-enter-from, .qr-leave-to { opacity: 0; }
</style>
