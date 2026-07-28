<script setup lang="ts">
import { ref, computed, onMounted } from "vue"
import { useI18n } from "vue-i18n"
import gsap from "gsap"

const { t: tx } = useI18n()
const activeFilter = ref("全部")
const filters = ["全部", "花鸟", "人物", "几何", "吉祥", "文字"]

const patterns = ref([
  { id: "peony", name: "牡丹纹", category: "花鸟", comp: "放射式", meaning: "富贵荣华" },
  { id: "fish", name: "双鱼纹", category: "花鸟", comp: "对称式", meaning: "年年有余" },
  { id: "butterfly", name: "蝴蝶纹", category: "花鸟", comp: "对称式", meaning: "长寿寓意" },
  { id: "dragon", name: "龙凤纹", category: "吉祥", comp: "对称式", meaning: "阴阳和合" },
  { id: "svastika", name: "万字纹", category: "几何", comp: "适合纹样", meaning: "万事如意" },
  { id: "fret", name: "回纹", category: "几何", comp: "连续纹样", meaning: "连绵不断" },
])

const filtered = computed(() =>
  activeFilter.value === "全部" ? patterns.value : patterns.value.filter(p => p.category === activeFilter.value)
)

onMounted(() => {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return
  gsap.fromTo(".pattern-card", { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, stagger: 0.06, duration: 0.5, ease: "power2.out" })
})
</script>

<template>
  <div class="page-patterns">
    <div class="patterns-content">
      <h2>{{ tx("patterns.title") }}</h2>
      <div class="pattern-filters">
        <button v-for="f in filters" :key="f" class="filter-btn" :class="{ active: activeFilter === f }" @click="activeFilter = f">
          {{ f === "全部" ? tx("patterns.filterAll") : f }}
        </button>
      </div>
      <div class="pattern-grid">
        <div v-for="p in filtered" :key="p.id" class="pattern-card">
          <div class="pattern-svg"><span class="pattern-glyph">{{ p.name[0] }}</span></div>
          <div class="pattern-info">
            <span class="pattern-name">{{ p.name }}</span>
            <span class="pattern-badge">{{ p.category }} · {{ p.comp }}</span>
            <span class="pattern-meaning">{{ p.meaning }}</span>
          </div>
        </div>
      </div>
      <p class="patterns-count">{{ tx("patterns.results", { count: filtered.length }) }}</p>
    </div>
  </div>
</template>

<style scoped>
.page-patterns { height: 100%; overflow-y: auto; background: var(--bg); }
.patterns-content { max-width: 960px; margin: 0 auto; padding: 64px 24px; }
h2 { font-family: var(--font-cn); font-size: calc(24px * var(--text-scale, 1)); color: var(--ink); letter-spacing: 3px; margin-bottom: 32px; }
.pattern-filters { display: flex; gap: 8px; margin-bottom: 36px; flex-wrap: wrap; }
.filter-btn { padding: 6px 16px; border-radius: 999px; font-family: var(--font-ui); font-size: 12px; color: var(--ink-2); border: 1px solid var(--sep); background: var(--bg-card); transition: all 0.2s; cursor: pointer; }
.filter-btn:hover { border-color: var(--accent); }
.filter-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.pattern-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 14px; }
.pattern-card { background: var(--bg-card); border: 1px solid var(--sep); border-radius: 8px; overflow: hidden; transition: all 0.25s var(--ease-out); }
.pattern-card:hover { border-color: var(--accent); transform: translateY(-2px); }
.pattern-svg { height: 100px; display: flex; align-items: center; justify-content: center; background: var(--canvas); }
.pattern-glyph { font-family: var(--font-cn); font-size: 36px; color: var(--accent); opacity: 0.25; }
.pattern-info { padding: 12px; }
.pattern-name { display: block; font-family: var(--font-cn); font-size: 14px; color: var(--ink); }
.pattern-badge { display: block; font-family: var(--font-ui); font-size: 10px; color: var(--accent); margin-top: 4px; text-transform: uppercase; letter-spacing: 1px; }
.pattern-meaning { display: block; font-family: var(--font-cn); font-size: 11px; color: var(--ink-3); margin-top: 4px; }
.patterns-count { text-align: center; font-family: var(--font-en); font-style: italic; font-size: 12px; color: var(--ink-3); margin-top: 24px; }
</style>
