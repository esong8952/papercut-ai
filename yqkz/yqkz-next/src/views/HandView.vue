<script setup lang="ts">
/* ================================================================
   掌上观纹（/hand）：评委扫码后在手机上全屏观看当前拼的纹样 3D。
   组合经 URL query 传入（f/m/c = 三圈层 unitId），非法值回落默认组合；
   bare 路由——不挂全站 header，进页即是纹样。
   ================================================================ */
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import Pattern3D from '@/components/ar/Pattern3D.vue'
import type { LabState } from '@/core/pattern-data'
import { DEFAULT_STATE, SLOT_NAMES, UNITS, unitById } from '@/core/pattern-data'
import { renderPattern, toSvgString } from '@/core/pattern-renderer'

const route = useRoute()

/** query 校验：id 必须真实存在，否则整组回落经典默认（防手输坏链接白屏） */
const state = computed<LabState>(() => {
  const q = route.query
  const pick = (v: unknown, fallback: string) =>
    typeof v === 'string' && UNITS.some((u) => u.id === v) ? v : fallback
  return {
    frame: pick(q.f, DEFAULT_STATE.frame),
    mid: pick(q.m, DEFAULT_STATE.mid),
    core: pick(q.c, DEFAULT_STATE.core),
  }
})

const svgString = computed(() => toSvgString(renderPattern(state.value)))

const caption = computed(() =>
  (['frame', 'mid', 'core'] as const)
    .map((s) => `〔${SLOT_NAMES[s]}〕${unitById(state.value[s]).name}`)
    .join('　'),
)

/** 透光模式：与桌面端观感一致 */
const lightbox = ref(false)
</script>

<template>
  <div class="hand-view" :class="{ lightbox }">
    <!-- 品牌符号：四角朱砂十字 -->
    <span v-for="n in 4" :key="n" class="hv-cross" :class="`c${n}`" aria-hidden="true"></span>

    <header class="hv-head">
      <h1 class="hv-title">掌上观纹</h1>
      <p class="hv-sub">YUEQING FINE-LINE PAPERCUT · IN YOUR HAND</p>
    </header>

    <div class="hv-stage">
      <Pattern3D :svg-string="svgString" :lightbox="lightbox" />
    </div>

    <footer class="hv-foot">
      <p class="hv-caption">{{ caption }}</p>
      <button class="hv-toggle" :class="{ on: lightbox }" @click="lightbox = !lightbox">
        {{ lightbox ? '关闭透光' : '透光模式' }}
      </button>
    </footer>
  </div>
</template>

<style scoped>
.hand-view {
  position: fixed;
  inset: 0;
  z-index: 300; /* 压过全站 header（bare 路由下 header 不渲染，此为兜底） */
  display: flex;
  flex-direction: column;
  background: var(--bg);
  transition: background 0.4s ease;
}
.hand-view.lightbox { background: #141210; }

.hv-cross { position: fixed; width: 11px; height: 11px; z-index: 2; }
.hv-cross::before, .hv-cross::after { content: ""; position: absolute; background: var(--red); }
.hv-cross::before { left: 5px; top: 0; width: 1px; height: 11px; }
.hv-cross::after { left: 0; top: 5px; width: 11px; height: 1px; }
.hv-cross.c1 { left: 10px; top: 10px; }
.hv-cross.c2 { right: 10px; top: 10px; }
.hv-cross.c3 { left: 10px; bottom: 10px; }
.hv-cross.c4 { right: 10px; bottom: 10px; }

.hv-head { padding: 30px 24px 10px; text-align: center; }
.hv-title { font-family: var(--font-cn); font-size: 17px; letter-spacing: 8px; text-indent: 8px; color: var(--ink); font-weight: 500; }
.hv-sub { margin-top: 6px; font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 3px; color: var(--ink-3); text-transform: uppercase; }
.lightbox .hv-title { color: #fff4e0; }
.lightbox .hv-sub { color: #8a8374; }

/* Pattern3D 是 absolute inset:0，需要 relative 容器撑起主区 */
.hv-stage { position: relative; flex: 1; min-height: 0; }

.hv-foot { padding: 12px 24px calc(18px + env(safe-area-inset-bottom)); text-align: center; }
.hv-caption { font-family: var(--font-cn); font-size: 12px; letter-spacing: 1.5px; color: var(--ink-2); }
.lightbox .hv-caption { color: #8a8374; }
.hv-toggle {
  margin-top: 10px; padding: 9px 32px;
  font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 3px;
  color: var(--accent); background: transparent; border: 1px solid var(--accent);
  cursor: pointer; transition: all 0.25s var(--ease-out);
}
.hv-toggle:hover, .hv-toggle.on { background: var(--accent); color: var(--bg); }
</style>
