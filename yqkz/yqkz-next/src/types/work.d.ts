export interface GalleryWork {
  id: string
  title: string
  titleEn: string
  desc: string
  descEn: string
  category: '花鸟' | '吉祥' | '几何' | '人物' | '文字'
  svgString: string
  thumbSvg: string
  layers?: SvgLayer[]
}

export interface SvgLayer {
  name: string
  nameEn: string
  groupSelector: string
}

/* ── 成果对比页（compare-data.json）── */

/** 量化指标：FID 越低越好，SSIM 越高越好，传承人评分满分 5 */
export interface CompareMetrics {
  fid: number
  ssim: number
  score: number
}

/** 对比滑块单侧素材：图片 URL 或内联 SVG 二选一 */
export interface CompareMedia {
  url?: string
  svgString?: string
}

export interface CompareSliderPair {
  id: string
  title: string
  desc?: string
  before: CompareMedia
  after: CompareMedia
  metrics: CompareMetrics
  mock?: boolean
}

export type CompareVerdictLevel = 'classic' | 'rare' | 'avoid'

export interface VerdictPair {
  id: string
  title: string
  compliantSvg: string
  violationSvg: string
  level: CompareVerdictLevel
  quote: string
  quoteSource: string
  mock?: boolean
}

/** 数据看板单期条目 */
export interface CompareDashboardEntry {
  phase: string
  name: string
  status: string
  metrics: CompareMetrics
  mock?: boolean
}
