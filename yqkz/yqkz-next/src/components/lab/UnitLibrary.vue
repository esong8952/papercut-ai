<script setup lang="ts">
import { computed } from 'vue'
import { useLabStore } from '@/stores/lab'
import type { SlotId } from '@/core/pattern-data'
import { SLOT_NAMES, UNITS } from '@/core/pattern-data'
import { motifTileSpecs } from '@/core/pattern-renderer'

const lab = useLabStore()
const slots: SlotId[] = ['frame', 'mid', 'core']
const slotChar: Record<SlotId, string> = { frame: '框', mid: '圈', core: '心' }

/** 每个单元当前占用的圈层（用于角标） */
const usedSlot = computed(() => {
  const map: Record<string, SlotId | undefined> = {}
  for (const s of slots) map[lab.state[s]] = s
  return map
})
</script>

<template>
  <aside class="lib-panel">
    <h3 class="lib-title">纹样单元库</h3>
    <p class="lib-sub">PATTERN UNITS · {{ UNITS.length }} / 30+</p>

    <div class="slot-tabs" role="tablist" aria-label="圈层选择">
      <button
        v-for="s in slots" :key="s"
        class="slot-tab" :class="{ active: lab.activeSlot === s }"
        role="tab" :aria-selected="lab.activeSlot === s"
        @click="lab.setActiveSlot(s)"
      >
        〔{{ SLOT_NAMES[s] }}〕
      </button>
    </div>

    <div class="lib-grid">
      <button
        v-for="u in UNITS" :key="u.id"
        class="tile" :class="{ used: usedSlot[u.id] }"
        :title="u.meaning"
        @click="lab.assignUnit(u.id)"
      >
        <svg viewBox="-20 -20 40 40" aria-hidden="true">
          <g stroke="currentColor" fill="none" stroke-linecap="round" stroke-linejoin="round">
            <path
              v-for="(p, i) in motifTileSpecs(u.id)" :key="i"
              :d="p.d" :stroke-width="p.sw" :transform="p.transform"
            />
          </g>
        </svg>
        <span class="tn">{{ u.name }}</span>
        <span class="ta">{{ u.alias }}</span>
        <span v-if="usedSlot[u.id]" class="badge">{{ slotChar[usedSlot[u.id]!] }}</span>
      </button>
    </div>

    <p class="lib-hint">点选纹样，放入当前圈层：<b>〔{{ SLOT_NAMES[lab.activeSlot] }}〕</b></p>
  </aside>
</template>

<style scoped>
/* 冷调展陈：面板不画框，靠留白与字重分层；圈层与选中态用墨色，朱砂只留给判定 */
.lib-title {
  font-family: var(--font-sans);
  font-size: var(--fs-h2); line-height: var(--lh-h2);
  font-weight: 600; color: var(--ink);
}
.lib-sub {
  font-family: var(--font-mono); font-size: var(--fs-label);
  letter-spacing: 0.08em; color: var(--ink-3); text-transform: uppercase;
  margin: 4px 0 20px;
}

.slot-tabs { display: flex; gap: 4px; margin-bottom: 20px; border-bottom: 1px solid var(--line); }
.slot-tab {
  position: relative; flex: 1; padding: 8px 0 10px;
  font-family: var(--font-sans); font-size: 13px; color: var(--ink-3);
  background: none; cursor: pointer;
  transition: color 0.2s var(--ease-out);
}
.slot-tab:hover { color: var(--ink); }
.slot-tab.active { color: var(--ink); font-weight: 600; }
.slot-tab.active::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: -1px;
  height: 2px; background: var(--ink);
}

.lib-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; }
.tile {
  position: relative; padding: 14px 6px 12px;
  text-align: center; color: var(--ink-2);
  background: none; border: none; border-radius: var(--radius); cursor: pointer;
  transition: background-color 0.2s var(--ease-out), color 0.2s var(--ease-out);
}
.tile:hover { background: var(--bg-2); color: var(--ink); }
.tile:active { transform: scale(0.98); }
.tile.used { color: var(--ink); }
.tile svg { width: 40px; height: 40px; display: block; margin: 0 auto 8px; overflow: visible; }
.tn { font-size: 13px; font-weight: 500; color: inherit; display: block; }
.ta {
  font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.08em;
  color: var(--ink-3); text-transform: uppercase; display: block; margin-top: 2px;
}
.badge {
  position: absolute; top: 6px; right: 6px;
  min-width: 18px; height: 18px; padding: 0 4px;
  background: var(--ink); color: var(--surface);
  font-size: 10px; display: grid; place-items: center; border-radius: var(--radius);
}

.lib-hint { margin-top: 16px; font-size: var(--fs-small); color: var(--ink-3); }
.lib-hint b { color: var(--ink); font-weight: 600; }
</style>
