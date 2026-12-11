<script setup lang="ts">
/* ================================================================
   实景观纹（/ar）：明信片扫码落地页。
   两档体验共用一路摄像头画面 ——
   · 悬浮观纹 float ：纹样悬在实景之上，随手机转动，零门槛绝不失败；
   · 明信片锚定 anchor：图像追踪把纹样钉在明信片上，从纸面立起来。
   任一环节不可用（无摄像头 / 非安全上下文 / 权限拒绝）都退回纯 3D，
   答辩现场不允许白屏。
   ================================================================ */
import { computed, defineAsyncComponent, onUnmounted, ref, shallowRef, watch } from 'vue'
import { useRoute } from 'vue-router'
import Pattern3D from '@/components/ar/Pattern3D.vue'
import { SLOT_NAMES, stateFromQuery, unitById } from '@/core/pattern-data'
import { renderPattern, toSvgString } from '@/core/pattern-renderer'
import {
  CameraError,
  cameraBlocker,
  composeSnapshot,
  startCamera,
  type CameraSession,
} from '@/core/ar-camera'
import { buildPostcard, buildPostcardPng, defaultInscription } from '@/core/postcard'
import { downloadBlob } from '@/core/grammar-export'

/* 图像追踪整条链路（mind-ar + tfjs）体积可观，只在切到锚定档时才拉 */
const ArAnchor = defineAsyncComponent(() => import('@/components/ar/ArAnchor.vue'))

type Mode = 'float' | 'anchor'

const route = useRoute()
const state = computed(() => stateFromQuery(route.query))
const svgString = computed(() => toSvgString(renderPattern(state.value)))

const caption = computed(() =>
  (['frame', 'mid', 'core'] as const)
    .map((s) => `〔${SLOT_NAMES[s]}〕${unitById(state.value[s]).name}`)
    .join('　'),
)

/** 进页即按 query 选档，缺省悬浮档（最稳的那一档） */
const mode = ref<Mode>(route.query.mode === 'anchor' ? 'anchor' : 'float')
/** 透光模式：暗底暖白描边，在多数实景底上比墨线更醒目 */
const lightbox = ref(true)

const session = shallowRef<CameraSession | null>(null)
const starting = ref(false)
/** 摄像头不可用时的说明；非空即进入降级（纯 3D） */
const camNote = ref('')
const blocker = cameraBlocker()
if (blocker) camNote.value = new CameraError(blocker).message

const videoLayer = ref<HTMLDivElement>()
const floatRef = ref<{ getCanvas: () => HTMLCanvasElement | null } | null>(null)
const anchorRef = ref<{ getCanvas: () => HTMLCanvasElement | null } | null>(null)

/** 锚定档的追踪目标：与实物明信片同源的正面图（编译用小图提速） */
const targetCanvas = shallowRef<HTMLCanvasElement | null>(null)
const anchorStatus = ref('')

/** 锚定失败（编译 / tfjs / WebGL 任一环节）就退回悬浮档，绝不留黑屏 */
function onAnchorFailed(reason: string) {
  mode.value = 'float'
  anchorStatus.value = `${reason}　已退回悬浮观纹`
}

const live = computed(() => !!session.value)

async function openCamera() {
  if (starting.value || session.value) return
  starting.value = true
  camNote.value = ''
  try {
    const s = await startCamera('environment')
    session.value = s
    // video 元素由 startCamera 创建，挂进铺底层；样式见 .av-video :deep(video)
    videoLayer.value?.appendChild(s.video)
  } catch (e) {
    camNote.value = e instanceof Error ? e.message : '摄像头启动失败'
  } finally {
    starting.value = false
  }
}

function closeCamera() {
  session.value?.stop()
  session.value?.video.remove()
  session.value = null
}

/** 锚定档需要目标图；构建一次后复用，避免每次切档重画 */
async function ensureTarget() {
  if (targetCanvas.value) return
  anchorStatus.value = '正在生成追踪目标…'
  targetCanvas.value = await buildPostcard(state.value, 'front', { width: 760 })
}

watch(mode, (m) => {
  if (m === 'anchor') void ensureTarget()
})
if (mode.value === 'anchor') void ensureTarget()

// 换组合意味着换一张明信片，旧目标图作废
watch(state, () => {
  targetCanvas.value = null
  if (mode.value === 'anchor') void ensureTarget()
})

/* ── 留影：实景 + 纹样合成一张 ── */
const shotBusy = ref(false)

async function shoot() {
  if (shotBusy.value) return
  shotBusy.value = true
  try {
    const gl = mode.value === 'anchor' ? anchorRef.value?.getCanvas() : floatRef.value?.getCanvas()
    const video = session.value?.video
    if (!video) return
    const blob = await composeSnapshot(video, gl ?? null, {
      caption: `${defaultInscription(state.value)}　${caption.value}`,
    })
    downloadBlob(blob, `细纹刻纸-实景留影-${Date.now()}.png`)
  } catch {
    anchorStatus.value = '留影失败，请重试'
  } finally {
    shotBusy.value = false
  }
}

/* ── 明信片：看完想要实物 ── */
const cardBusy = ref(false)

async function downloadCard(side: 'front' | 'back') {
  if (cardBusy.value) return
  cardBusy.value = true
  try {
    const blob = await buildPostcardPng(state.value, side)
    downloadBlob(blob, `细纹刻纸明信片-${side === 'front' ? '正面' : '背面'}.png`)
  } finally {
    cardBusy.value = false
  }
}

onUnmounted(closeCamera)
</script>

<template>
  <div class="ar-view" :class="{ lightbox }">
    <span v-for="n in 4" :key="n" class="av-cross" :class="`c${n}`" aria-hidden="true"></span>

    <header class="av-head">
      <h1 class="av-title">实景观纹</h1>
      <p class="av-sub">YUEQING FINE-LINE PAPERCUT · AUGMENTED REALITY</p>
    </header>

    <div class="av-stage">
      <!-- 实景铺底：摄像头 video 由脚本插入 -->
      <div ref="videoLayer" class="av-video" aria-hidden="true"></div>

      <!-- 悬浮档与降级态共用同一渲染器，只差 overlay -->
      <Pattern3D
        v-if="mode === 'float' || !live"
        ref="floatRef"
        :svg-string="svgString"
        :lightbox="lightbox"
        :overlay="live"
      />
      <ArAnchor
        v-else-if="session"
        ref="anchorRef"
        :svg-string="svgString"
        :video="session.video"
        :target="targetCanvas"
        :lightbox="lightbox"
        @status="anchorStatus = $event"
        @failed="onAnchorFailed"
      />

      <!-- 未开摄像头：引导卡（移动端必须由用户手势触发采集） -->
      <div v-if="!live" class="av-gate">
        <p class="av-gate-t">让纹样落进你眼前的这张桌子</p>
        <p v-if="camNote" class="av-gate-note">{{ camNote }}　当前为纯立体预览</p>
        <p v-else class="av-gate-note">开启后请把镜头对准明信片正面</p>
        <button v-if="!camNote" class="av-btn primary" :disabled="starting" @click="openCamera">
          {{ starting ? '正在开启…' : '开启实景' }}
        </button>
      </div>

      <p v-else-if="anchorStatus" class="av-status">{{ anchorStatus }}</p>
    </div>

    <footer class="av-foot">
      <p class="av-caption">{{ caption }}</p>

      <div v-if="live" class="av-modes">
        <button class="av-tab" :class="{ on: mode === 'float' }" @click="mode = 'float'">悬浮观纹</button>
        <button class="av-tab" :class="{ on: mode === 'anchor' }" @click="mode = 'anchor'">明信片锚定</button>
      </div>

      <div class="av-acts">
        <button class="av-btn" @click="lightbox = !lightbox">{{ lightbox ? '墨线' : '透光' }}</button>
        <button v-if="live" class="av-btn" :disabled="shotBusy" @click="shoot">
          {{ shotBusy ? '合成中…' : '留影' }}
        </button>
        <button v-if="live" class="av-btn" @click="closeCamera">关闭实景</button>
        <button class="av-btn" :disabled="cardBusy" @click="downloadCard('front')">明信片正面</button>
        <button class="av-btn" :disabled="cardBusy" @click="downloadCard('back')">背面</button>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.ar-view {
  position: fixed;
  inset: 0;
  z-index: 300;
  display: flex;
  flex-direction: column;
  background: var(--bg);
  transition: background 0.4s ease;
}
.ar-view.lightbox { background: #141210; }

.av-cross { position: fixed; width: 11px; height: 11px; z-index: 4; }
.av-cross::before, .av-cross::after { content: ""; position: absolute; background: var(--ink-4); }
.av-cross::before { left: 5px; top: 0; width: 1px; height: 11px; }
.av-cross::after { left: 0; top: 5px; width: 11px; height: 1px; }
.av-cross.c1 { left: 10px; top: 10px; }
.av-cross.c2 { right: 10px; top: 10px; }
.av-cross.c3 { left: 10px; bottom: 10px; }
.av-cross.c4 { right: 10px; bottom: 10px; }

.av-head { position: relative; z-index: 3; padding: 26px 24px 8px; text-align: center; }
.av-title { font-family: var(--font-cn); font-size: 17px; letter-spacing: 0.04em; color: var(--ink); font-weight: 500; }
.av-sub { margin-top: 6px; font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 0.04em; color: var(--ink-3); text-transform: uppercase; }
.lightbox .av-title { color: #fff4e0; }
.lightbox .av-sub { color: #8a8374; }

.av-stage { position: relative; flex: 1; min-height: 0; overflow: hidden; }

/* 摄像头铺底：满幅裁切，纹样画布在其之上（Pattern3D 为 absolute inset:0） */
.av-video { position: absolute; inset: 0; z-index: 0; background: #0b0a09; }
.av-video :deep(video) { display: block; width: 100%; height: 100%; object-fit: cover; }

.av-gate {
  position: absolute; inset: 0; z-index: 2;
  display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
  gap: 12px; padding-bottom: 42px; text-align: center;
  background: linear-gradient(to top, rgba(10, 9, 8, 0.5), transparent 46%);
}
.av-gate-t { font-family: var(--font-cn); font-size: 15px; letter-spacing: 0.04em; color: #fff4e0; text-shadow: 0 1px 6px rgba(0, 0, 0, 0.6); }
.av-gate-note { max-width: 300px; font-family: var(--font-cn); font-size: 11.5px; line-height: 1.7; color: #cfc7b6; text-shadow: 0 1px 6px rgba(0, 0, 0, 0.6); }

.av-status {
  position: absolute; left: 0; right: 0; bottom: 14px; z-index: 2; text-align: center;
  font-family: var(--font-cn); font-size: 12px; letter-spacing: 0.04em; color: #fff4e0;
  text-shadow: 0 1px 6px rgba(0, 0, 0, 0.6); pointer-events: none;
}

.av-foot { position: relative; z-index: 3; padding: 12px 20px calc(16px + env(safe-area-inset-bottom)); text-align: center; }
.av-caption { font-family: var(--font-cn); font-size: 12px; letter-spacing: 1.5px; color: var(--ink-2); }
.lightbox .av-caption { color: #8a8374; }

.av-modes { display: flex; justify-content: center; margin-top: 10px; }
.av-tab {
  padding: 8px 22px; font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 0.04em;
  color: var(--ink-3); background: transparent; border: 1px solid var(--line);
  cursor: pointer; transition: all 0.25s var(--ease-out);
}
.av-tab + .av-tab { border-left: none; }
.av-tab.on { color: var(--bg); background: var(--ink); border-color: var(--ink); }
.lightbox .av-tab { color: #8a8374; border-color: #3a3630; }
.lightbox .av-tab.on { color: #141210; background: #fff4e0; border-color: #fff4e0; }

.av-acts { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 10px; }
.av-btn {
  padding: 8px 18px; font-family: var(--font-cn); font-size: 12px; letter-spacing: 0.04em;
  color: var(--accent); background: transparent; border: 1px solid var(--accent);
  cursor: pointer; transition: all 0.25s var(--ease-out);
}
.av-btn:hover:not(:disabled) { background: var(--accent); color: var(--bg); }
.av-btn:disabled { opacity: 0.45; cursor: default; }
.av-btn.primary { padding: 10px 30px; font-size: 13px; color: var(--ink); border-color: var(--ink); }
.av-btn.primary:hover:not(:disabled) { background: var(--ink); color: var(--surface); }
</style>
