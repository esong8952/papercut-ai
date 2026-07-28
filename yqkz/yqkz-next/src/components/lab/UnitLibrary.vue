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
.lib-panel { border: 1px solid var(--ink-4); background: var(--bg-card); padding: 20px; }
.lib-title { font-family: var(--font-cn); font-size: 16px; letter-spacing: 4px; color: var(--ink); display: flex; align-items: center; gap: 10px; }
.lib-title::after { content: ""; flex: 1; height: 1px; background: var(--ink-4); }
.lib-sub { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 2px; color: var(--ink-3); text-transform: uppercase; margin: 6px 0 14px; }

.slot-tabs { display: flex; gap: 6px; margin-bottom: 14px; }
.slot-tab { flex: 1; padding: 7px 0; font-family: var(--font-cn); font-size: 13px; letter-spacing: 2px; color: var(--ink-2); border: 1px solid var(--ink-4); background: var(--bg); cursor: pointer; transition: all 0.25s var(--ease-out); }
.slot-tab:hover { border-color: var(--ink); color: var(--ink); }
.slot-tab.active { border-color: var(--red); color: var(--red); background: var(--red-tint); }

.lib-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.tile { position: relative; border: 1px solid var(--ink-4); background: var(--bg); padding: 10px 6px 8px; cursor: pointer; text-align: center; color: var(--ink); transition: transform 0.25s var(--ease-out), border-color 0.25s, box-shadow 0.25s; }
.tile:hover { transform: translateY(-3px); border-color: var(--ink); box-shadow: 0 6px 18px rgba(22, 21, 17, 0.08); }
.tile.used { border-color: var(--red); }
.tile svg { width: 44px; height: 44px; display: block; margin: 0 auto 6px; overflow: visible; }
.tn { font-size: 12.5px; font-weight: 500; letter-spacing: 1px; color: var(--ink); display: block; }
.ta { font-family: var(--font-mono); font-size: 8px; letter-spacing: 1.5px; color: var(--ink-3); text-transform: uppercase; display: block; margin-top: 2px; }
.badge { position: absolute; top: -1px; right: -1px; width: 20px; height: 20px; background: var(--red); color: #fff; font-size: 10px; font-family: var(--font-cn); display: grid; place-items: center; }

.lib-hint { margin-top: 14px; font-size: 12px; color: var(--ink-3); letter-spacing: 1px; }
.lib-hint b { color: var(--red); font-weight: 500; }
</style>
