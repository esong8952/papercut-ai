/* ================================================================
   四阶段技术路线 —— 全站唯一事实来源
   AboutView 路线图 / CompareView 进度条 / ProjectFooter 落款 /
   AppHeader 进度锚点共用，改这里即可全站同步。
   注：compare-data.json 的 dashboard 是阶段四模型评测的 mock
   口径（LoRA v1/v2 · 已测/待训练），语义不同，不并入本表。
   ================================================================ */

export interface Phase {
  no: string
  name: string
  desc: string
  /** 可验收产出物（答辩口径） */
  out: string
  status: '进行中' | '待开始'
}

export const PHASES: Phase[] = [
  { no: '一', name: '语法采集', desc: '纹样单元库 + 传承人访谈校对规则表', out: '纹样单元库 · 语法规则表 · 语法实验室工具', status: '进行中' },
  { no: '二', name: '数据构建', desc: '语法标注样本集 → LoRA 训练数据', out: 'JSON 语法标注数据集', status: '待开始' },
  { no: '三', name: '模型训练', desc: 'kohya_ss 训练 · 触发词 yueqing_xwkz', out: '细纹刻纸 LoRA 模型权重', status: '待开始' },
  { no: '四', name: '效果对比', desc: '通用模型 vs 语法约束模型 拉杆对比', out: '量化评估报告（FID / SSIM / 传承人评分）', status: '待开始' },
]

/** 当前期（第一个「进行中」；全部完成后取最后一期） */
export const CURRENT_PHASE: Phase =
  PHASES.find((p) => p.status === '进行中') ?? PHASES[PHASES.length - 1]
