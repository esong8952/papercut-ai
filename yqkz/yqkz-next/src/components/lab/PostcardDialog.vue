<script setup lang="ts">
/* ================================================================
   明信片工坊：把当前组合做成可打印实物 + 扫码进实景 AR
   正面即 AR 追踪目标，故此处导出的图与 /ar 页现场编译的图同源。
   ================================================================ */
import { computed, nextTick, ref, watch } from 'vue'
import QRCode from 'qrcode'
import { useLabStore } from '@/stores/lab'
import { SLOT_NAMES, unitById } from '@/core/pattern-data'
import { POSTCARD, buildPostcard, buildPostcardPng, defaultInscription, postcardArUrl } from '@/core/postcard'
import { downloadBlob } from '@/core/grammar-export'

const props = defineProps<{ open: boolean }>()
const emit = defineEmits<{ close: [] }>()

const lab = useLabStore()

type Side = 'front' | 'back'
const side = ref<Side>('front')
const previewUrl = ref('')
const busy = ref(false)
const qrCanvas = ref<HTMLCanvasElement>()

const arUrl = computed(() => postcardArUrl(lab.state))
const title = computed(() => defaultInscription(lab.state))
const caption = computed(() =>
  (['frame', 'mid', 'core'] as const)
    .map((s) => `〔${SLOT_NAMES[s]}〕${unitById(lab.state[s]).name}`)
    .join('　'),
)
/** localhost 手机扫不到，弹层里直说 */
const isLocalhost = ['localhost', '127.0.0.1'].includes(location.hostname)

/** 预览用小图（720px）；下载才走 300dpi 全尺寸 */
async function refresh() {
  busy.value = true
  try {
    const canvas = await buildPostcard(lab.state, side.value, { width: 720 })
    previewUrl.value = canvas.toDataURL('image/png')
  } finally {
    busy.value = false
  }
}

async function drawQr() {
  await nextTick()
  if (!qrCanvas.value) return
  await QRCode.toCanvas(qrCanvas.value, arUrl.value, {
    width: 320, // 2x 绘制，CSS 缩回 160
    margin: 1,
    color: { dark: '#14161A', light: '#F4F5F6' },
  })
}

watch(
  () => [props.open, side.value, lab.state.frame, lab.state.mid, lab.state.core],
  () => {
    if (!props.open) return
    void refresh()
    void drawQr()
  },
  { immediate: true },
)

async function download(target: Side) {
  if (busy.value) return
  busy.value = true
  try {
    const blob = await buildPostcardPng(lab.state, target)
    downloadBlob(blob, `细纹刻纸明信片-${title.value}-${target === 'front' ? '正面' : '背面'}.png`)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <Teleport to="body">
    <!-- appear：外层用 v-if 懒挂载，进场动画需显式开启 -->
    <Transition name="pc" appear>
      <div v-if="open" class="pc-mask" @click.self="emit('close')">
        <section class="pc-card" role="dialog" aria-label="明信片工坊">
          <span v-for="n in 4" :key="n" class="pc-cross" :class="`p${n}`" aria-hidden="true"></span>

          <h2 class="pc-title">苗韵物语 · 明信片</h2>
          <p class="pc-sub">{{ POSTCARD.mmW }}×{{ POSTCARD.mmH }}mm · {{ POSTCARD.dpi }}dpi · 可直接印刷</p>

          <div class="pc-body">
            <div class="pc-preview">
              <img v-if="previewUrl" :src="previewUrl" :alt="`明信片${side === 'front' ? '正面' : '背面'}预览`" />
              <p v-else class="pc-wait">正在排版…</p>
            </div>

            <div class="pc-side">
              <canvas ref="qrCanvas" class="pc-qr"></canvas>
              <p class="pc-qr-note">扫码进入实景观纹</p>
              <p class="pc-qr-note dim">镜头对准明信片正面，纹样从纸面立起</p>
            </div>
          </div>

          <p class="pc-caption">{{ title }}　{{ caption }}</p>

          <div class="pc-tabs">
            <button class="pc-tab" :class="{ on: side === 'front' }" @click="side = 'front'">看正面</button>
            <button class="pc-tab" :class="{ on: side === 'back' }" @click="side = 'back'">看背面</button>
          </div>

          <div class="pc-acts">
            <button class="pc-btn" :disabled="busy" @click="download('front')">下载正面</button>
            <button class="pc-btn" :disabled="busy" @click="download('back')">下载背面</button>
            <a class="pc-btn primary" :href="arUrl">本机试玩实景</a>
          </div>

          <p v-if="isLocalhost" class="pc-warn">
            当前是 localhost 地址：本机点「本机试玩实景」可用；要让手机扫码，请改用启动窗口里的 Network 局域网地址（手机端摄像头还需 https，答辩演示建议直接用本机）
          </p>
          <p class="pc-foot">点击空白处关闭</p>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.pc-mask { position: fixed; inset: 0; z-index: 400; background: rgba(26, 24, 22, 0.38); display: grid; place-items: center; padding: 20px; overflow: auto; }
.pc-card { position: relative; width: min(680px, calc(100vw - 40px)); border: 1px solid var(--line); background: var(--bg-card); padding: 26px 26px 18px; text-align: center; box-shadow: 0 10px 40px rgba(22, 21, 17, 0.12); }
.pc-cross { position: absolute; width: 9px; height: 9px; }
.pc-cross::before, .pc-cross::after { content: ""; position: absolute; background: var(--ink-4); }
.pc-cross::before { left: 4px; top: 0; width: 1px; height: 9px; }
.pc-cross::after { left: 0; top: 4px; width: 9px; height: 1px; }
.pc-cross.p1 { left: -5px; top: -5px; }
.pc-cross.p2 { right: -5px; top: -5px; }
.pc-cross.p3 { left: -5px; bottom: -5px; }
.pc-cross.p4 { right: -5px; bottom: -5px; }

.pc-title { font-family: var(--font-cn); font-size: 15px; letter-spacing: 0.04em; color: var(--ink); font-weight: 500; }
.pc-sub { margin-top: 6px; font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.04em; color: var(--ink-3); }

.pc-body { display: flex; gap: 18px; align-items: flex-start; margin-top: 18px; }
.pc-preview { flex: 1; min-width: 0; border: 1px solid var(--line); background: var(--bg); aspect-ratio: 148 / 100; display: grid; place-items: center; overflow: hidden; }
.pc-preview img { display: block; width: 100%; height: 100%; object-fit: contain; }
.pc-wait { font-family: var(--font-cn); font-size: 11.5px; letter-spacing: 0.04em; color: var(--ink-3); }

.pc-side { width: 170px; flex: none; }
.pc-qr { display: block; width: 160px; height: 160px; margin: 0 auto; border: 1px solid var(--line); }
.pc-qr-note { margin-top: 8px; font-family: var(--font-cn); font-size: 11px; letter-spacing: 1px; color: var(--ink-2); }
.pc-qr-note.dim { margin-top: 4px; font-size: 10px; line-height: 1.7; color: var(--ink-3); }

.pc-caption { margin-top: 14px; font-family: var(--font-cn); font-size: 12px; letter-spacing: 1px; color: var(--ink-2); }

.pc-tabs { display: flex; justify-content: center; margin-top: 12px; }
.pc-tab { padding: 7px 20px; font-family: var(--font-cn); font-size: 12px; letter-spacing: 0.04em; color: var(--ink-3); background: transparent; border: 1px solid var(--line); cursor: pointer; transition: all 0.25s var(--ease-out); }
.pc-tab + .pc-tab { border-left: none; }
.pc-tab.on { color: var(--bg); background: var(--ink); border-color: var(--ink); }

.pc-acts { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 12px; }
.pc-btn { padding: 8px 20px; font-family: var(--font-cn); font-size: 12px; letter-spacing: 0.04em; color: var(--accent); background: transparent; border: 1px solid var(--accent); cursor: pointer; text-decoration: none; transition: all 0.25s var(--ease-out); }
.pc-btn:hover:not(:disabled) { background: var(--accent); color: var(--bg); }
.pc-btn:disabled { opacity: 0.45; cursor: default; }
.pc-btn.primary { color: var(--ink); border-color: var(--ink); }
.pc-btn.primary:hover { background: var(--ink); color: var(--surface); }

.pc-warn { margin-top: 12px; padding: 8px 10px; border: 1px dashed var(--red); font-size: 10.5px; letter-spacing: 1px; line-height: 1.7; color: var(--red); text-align: left; }
.pc-foot { margin-top: 12px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.04em; color: var(--ink-3); }

.pc-enter-active, .pc-leave-active { transition: opacity 0.2s ease; }
.pc-enter-from, .pc-leave-to { opacity: 0; }

@media (max-width: 560px) {
  .pc-body { flex-direction: column; }
  .pc-side { width: 100%; }
}
</style>
