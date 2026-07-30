<script setup lang="ts">
import { computed, ref } from 'vue'
import { useLabStore } from '@/stores/lab'
import type { GrammarAnnotation } from '@/core/grammar-export'
import { downloadText } from '@/core/grammar-export'
import { unitById } from '@/core/pattern-data'
import { renderPattern } from '@/core/pattern-renderer'

const lab = useLabStore()

type Filter = 'all' | 'valid' | 'violation'
const filter = ref<Filter>('all')
const checked = ref<Set<string>>(new Set())
const previewId = ref('')

const filterTabs: { id: Filter; label: string }[] = [
  { id: 'all', label: '全部' },
  { id: 'valid', label: 'VALID' },
  { id: 'violation', label: 'VIOLATION' },
]

const isViolation = (a: GrammarAnnotation) => a.verdicts.some((v) => v.level === 'avoid')

/** 倒序（最新在前）+ 筛选 */
const list = computed(() => {
  const items = [...lab.history].reverse()
  if (filter.value === 'valid') return items.filter((a) => !isViolation(a))
  if (filter.value === 'violation') return items.filter(isViolation)
  return items
})

/* 只渲染一份预览，保证性能（不做全列表缩略图） */
const previewAnno = computed(() => list.value.find((a) => a.id === previewId.value) ?? null)
const previewRender = computed(() => {
  const a = previewAnno.value
  return a ? renderPattern({ frame: a.frame, mid: a.mid, core: a.core }) : null
})

const remain = computed(() => Math.max(0, lab.TRAIN_TARGET - lab.sampleCount))
const pct = computed(() => Math.min(100, (lab.sampleCount / lab.TRAIN_TARGET) * 100))

const names = (a: GrammarAnnotation) =>
  [a.frame, a.mid, a.core].map((id) => unitById(id).name).join(' · ')

function toggleCheck(id: string) {
  const s = new Set(checked.value)
  if (s.has(id)) s.delete(id)
  else s.add(id)
  checked.value = s
}

function removeOne(id: string) {
  lab.removeSample(id)
  if (previewId.value === id) previewId.value = ''
  const s = new Set(checked.value)
  s.delete(id)
  checked.value = s
}

/* JSONL：每行一条标注，kohya 数据管线直接可用 */
function exportJsonl(items: GrammarAnnotation[]) {
  if (!items.length) return
  downloadText(
    items.map((a) => JSON.stringify(a)).join('\n'),
    `细纹刻纸-语法样本-${items.length}组.jsonl`,
    'application/x-ndjson',
  )
}
const exportChecked = () => exportJsonl(list.value.filter((a) => checked.value.has(a.id)))
const exportAll = () => exportJsonl(list.value)
</script>

<template>
  <Teleport to="body">
    <Transition name="drawer">
      <div v-if="lab.drawerOpen" class="drawer-root">
        <div class="mask" @click="lab.drawerOpen = false" />
        <aside class="drawer" role="dialog" aria-label="语法样本集">
          <header class="dr-head">
            <h3 class="dr-title">语法样本集</h3>
            <button class="dr-close" aria-label="关闭" @click="lab.drawerOpen = false">✕</button>
          </header>

          <div class="progress">
            <p class="pg-label">
              <span v-if="remain">距首期训练目标还差 <b>{{ remain }}</b> 组</span>
              <span v-else>首期训练目标已达成</span>
              <span class="pg-num">{{ lab.sampleCount }} / {{ lab.TRAIN_TARGET }}</span>
            </p>
            <div class="pg-track"><div class="pg-fill" :style="{ width: pct + '%' }" /></div>
          </div>

          <div class="filter-tabs">
            <button
              v-for="t in filterTabs" :key="t.id"
              class="ft" :class="{ active: filter === t.id }"
              @click="filter = t.id"
            >{{ t.label }}</button>
          </div>

          <!-- 单份预览 -->
          <div v-if="previewRender && previewAnno" class="dr-preview">
            <svg :viewBox="`0 0 ${previewRender.size} ${previewRender.size}`" aria-hidden="true">
              <defs>
                <clipPath id="drawer-clip">
                  <circle :cx="previewRender.center" :cy="previewRender.center" :r="previewRender.clipRadius" />
                </clipPath>
              </defs>
              <g fill="none" stroke="var(--ink)" stroke-linecap="round" stroke-linejoin="round">
                <path
                  v-for="(p, i) in previewRender.paths.filter((x) => !x.clipped)" :key="`o${i}`"
                  :d="p.d" :stroke-width="p.sw" :transform="p.transform"
                />
                <g clip-path="url(#drawer-clip)">
                  <path
                    v-for="(p, i) in previewRender.paths.filter((x) => x.clipped)" :key="`c${i}`"
                    :d="p.d" :stroke-width="p.sw" :transform="p.transform"
                  />
                </g>
              </g>
            </svg>
            <p class="dp-caption">{{ previewAnno.id }} · {{ names(previewAnno) }}</p>
          </div>

          <div class="dr-list">
            <p v-if="!list.length" class="dr-empty">拼一个组合，样本自动入册</p>
            <div
              v-for="a in list" :key="a.id"
              class="row" :class="{ current: previewId === a.id }"
              @click="previewId = a.id"
            >
              <input
                type="checkbox" class="ck"
                :checked="checked.has(a.id)"
                @click.stop="toggleCheck(a.id)"
              />
              <span class="rid">{{ a.id }}</span>
              <span class="rn">{{ names(a) }}</span>
              <span class="rtag" :class="{ vio: isViolation(a) }">{{ isViolation(a) ? 'VIOLATION' : 'VALID' }}</span>
              <button class="rdel" aria-label="删除样本" @click.stop="removeOne(a.id)">删</button>
            </div>
          </div>

          <footer class="dr-foot">
            <button class="fb" :disabled="!checked.size" @click="exportChecked">
              导出选中 JSONL（{{ checked.size }}）
            </button>
            <button class="fb ghost" :disabled="!list.length" @click="exportAll">
              导出全部（当前筛选）
            </button>
          </footer>
        </aside>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.drawer-root { position: fixed; inset: 0; z-index: 100; }
.mask { position: absolute; inset: 0; background: rgba(22, 21, 17, 0.35); }
.drawer { position: absolute; top: 0; right: 0; bottom: 0; width: min(420px, 92vw); background: var(--bg); border-left: 1px solid var(--ink-4); display: flex; flex-direction: column; padding: 20px; }

.drawer-enter-active, .drawer-leave-active { transition: opacity 0.3s var(--ease-out); }
.drawer-enter-active .drawer, .drawer-leave-active .drawer { transition: transform 0.3s var(--ease-out); }
.drawer-enter-from, .drawer-leave-to { opacity: 0; }
.drawer-enter-from .drawer, .drawer-leave-to .drawer { transform: translateX(100%); }

.dr-head { display: flex; align-items: center; justify-content: space-between; }
.dr-title { font-family: var(--font-cn); font-size: 16px; letter-spacing: 4px; color: var(--ink); }
.dr-close { width: 30px; height: 30px; border: 1px solid var(--ink-4); background: var(--bg); color: var(--ink-2); cursor: pointer; transition: all 0.2s; }
.dr-close:hover { border-color: var(--ink); color: var(--ink); }

/* 进度：数据层靛蓝 */
.progress { margin-top: 14px; }
.pg-label { display: flex; justify-content: space-between; font-size: 12px; letter-spacing: 1px; color: var(--ink-2); margin-bottom: 6px; }
.pg-label b { font-family: var(--font-mono); color: var(--accent); font-weight: 500; }
.pg-num { font-family: var(--font-mono); font-size: 11px; color: var(--accent); }
.pg-track { height: 4px; background: var(--ink-4); }
.pg-fill { height: 100%; background: var(--accent); transition: width 0.4s var(--ease-out); }

.filter-tabs { display: flex; gap: 6px; margin-top: 14px; }
.ft { flex: 1; padding: 6px 0; font-family: var(--font-mono); font-size: 10px; letter-spacing: 1.5px; color: var(--ink-2); background: var(--bg); border: 1px solid var(--ink-4); cursor: pointer; transition: all 0.2s var(--ease-out); }
.ft:hover { border-color: var(--ink); color: var(--ink); }
.ft.active { border-color: var(--ink); background: var(--ink); color: var(--bg); }

.dr-preview { margin-top: 12px; border: 1px solid var(--ink-4); background: var(--bg-card); padding: 10px; text-align: center; }
.dr-preview svg { width: 150px; height: 150px; }
.dp-caption { font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 1px; color: var(--ink-3); margin-top: 4px; }

.dr-list { flex: 1; min-height: 0; overflow-y: auto; margin-top: 12px; border-top: 1px solid var(--ink-4); }
.dr-empty { padding: 40px 0; text-align: center; font-size: 13px; letter-spacing: 2px; color: var(--ink-3); }
.row { display: flex; align-items: center; gap: 8px; padding: 9px 4px; border-bottom: 1px solid var(--ink-4); cursor: pointer; transition: background 0.15s; }
.row:hover { background: var(--bg-card); }
.row.current { background: var(--bg-card); box-shadow: inset 2px 0 0 var(--accent); }
.ck { flex: none; accent-color: var(--accent); cursor: pointer; }
.rid { flex: none; font-family: var(--font-mono); font-size: 9.5px; color: var(--accent); letter-spacing: 0.5px; }
.rn { flex: 1; min-width: 0; font-size: 12px; color: var(--ink); letter-spacing: 0.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rtag { flex: none; font-family: var(--font-mono); font-size: 8px; letter-spacing: 1px; padding: 2px 6px; border: 1px solid var(--ink-4); color: var(--ink-3); }
.rtag.vio { border-color: var(--red); color: var(--red); background: var(--red-tint); }
.rdel { flex: none; width: 22px; height: 22px; font-size: 10px; font-family: var(--font-cn); color: var(--ink-3); background: none; border: 1px solid transparent; cursor: pointer; transition: all 0.15s; }
.rdel:hover { color: var(--red); border-color: var(--red); }

.dr-foot { display: flex; gap: 8px; padding-top: 14px; }
.fb { flex: 1; padding: 10px 0; font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 1.5px; color: var(--bg); background: var(--ink); border: 1px solid var(--ink); cursor: pointer; transition: opacity 0.2s; }
.fb:hover:not(:disabled) { opacity: 0.85; }
.fb.ghost { background: var(--bg); color: var(--ink); }
.fb:disabled { opacity: 0.35; cursor: not-allowed; }
</style>
