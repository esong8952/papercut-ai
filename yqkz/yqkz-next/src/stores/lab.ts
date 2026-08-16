import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { del, get, set } from 'idb-keyval'
import type { LabState, SlotId } from '@/core/pattern-data'
import { CLASSICS, DEFAULT_STATE, UNITS } from '@/core/pattern-data'
import { renderPattern } from '@/core/pattern-renderer'
import { evaluateGrammar } from '@/core/grammar-rules'
import type { GrammarAnnotation } from '@/core/grammar-export'
import { buildAnnotation } from '@/core/grammar-export'

const IDB_COUNT = 'yqkz-lab-sample-count'
const IDB_HISTORY = 'yqkz-lab-history'
const SLOT_ORDER: SlotId[] = ['frame', 'mid', 'core']
/** 首期 LoRA 训练目标样本数 */
const TRAIN_TARGET = 100

export const useLabStore = defineStore('lab', () => {
  const state = ref<LabState>({ ...DEFAULT_STATE })
  const activeSlot = ref<SlotId>('frame')
  const sampleCount = ref(0)
  /** 组合历史 = 语法样本集（沉淀为训练数据） */
  const history = ref<GrammarAnnotation[]>([])
  /** 由 PatternPreview 量测后写回（需要 DOM getTotalLength） */
  const measuredLenCm = ref(0)
  /** 样本集抽屉开关（GrammarPanel 入口 / LabView 挂载） */
  const drawerOpen = ref(false)
  /** 判定动画代数：每换一次组合 +1，驱动评语卡落章/圈注动画重放 */
  const verdictGen = ref(0)

  const render = computed(() => renderPattern(state.value))
  const verdicts = computed(() => evaluateGrammar(state.value))

  // 从 idb 恢复：旧结构数据反序列化失败时清库降级，不得把异常抛到页面
  async function hydrate() {
    try {
      const [count, hist] = await Promise.all([get<number>(IDB_COUNT), get<GrammarAnnotation[]>(IDB_HISTORY)])
      if (typeof count === 'number') sampleCount.value = count
      if (Array.isArray(hist)) history.value = hist
    } catch (e) {
      console.warn('[lab] 样本集本地缓存读取失败，已清理并以默认态启动', e)
      await Promise.all([del(IDB_COUNT), del(IDB_HISTORY)]).catch(() => {})
    }
  }

  function persist() {
    set(IDB_COUNT, sampleCount.value).catch((e) => console.warn('[lab] 样本计数写入失败', e))
    // 最多存 200 条
    set(IDB_HISTORY, history.value.slice(-200)).catch((e) => console.warn('[lab] 样本集写入失败', e))
  }

  function recordSample() {
    sampleCount.value++
    const anno = buildAnnotation(state.value, verdicts.value, render.value, sampleCount.value)
    history.value.push(anno)
    persist()
    return anno
  }

  function assignUnit(id: string) {
    state.value = { ...state.value, [activeSlot.value]: id }
    verdictGen.value++
    recordSample()
    // 自动推进到下一个圈层
    const idx = SLOT_ORDER.indexOf(activeSlot.value)
    if (idx < 2) activeSlot.value = SLOT_ORDER[idx + 1]
  }

  function setActiveSlot(slot: SlotId) {
    activeSlot.value = slot
  }

  function randomClassic() {
    const key = (s: string[]) => s.join(',')
    const cur = key([state.value.frame, state.value.mid, state.value.core])
    let pick: [string, string, string]
    do {
      pick = CLASSICS[Math.floor(Math.random() * CLASSICS.length)]
    } while (key(pick) === cur)
    state.value = { frame: pick[0], mid: pick[1], core: pick[2] }
    verdictGen.value++
    recordSample()
  }

  /** 试忌演示：三圈同纹必触发「偷懒」忌评（all-same avoid），
      把红笔圈错题这出戏变成访客必然看到的交互高潮；
      违规组合同样是训练数据，照常记入样本集 */
  function taboo() {
    const u = UNITS[Math.floor(Math.random() * UNITS.length)]
    state.value = { frame: u.id, mid: u.id, core: u.id }
    verdictGen.value++
    recordSample()
  }

  function removeSample(id: string) {
    history.value = history.value.filter((a) => a.id !== id)
    persist() // sampleCount 不回退，保持编号唯一
  }

  function reset() {
    state.value = { ...DEFAULT_STATE }
    verdictGen.value++
  }

  return {
    state, activeSlot, sampleCount, history, measuredLenCm, drawerOpen, verdictGen, TRAIN_TARGET,
    render, verdicts,
    hydrate, assignUnit, setActiveSlot, randomClassic, taboo, reset, recordSample, removeSample,
  }
})
