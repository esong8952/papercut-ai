export interface Pattern {
  id: string
  name: string
  nameEn: string
  nameJa: string
  category: '花鸟' | '人物' | '几何' | '吉祥' | '文字'
  composition: '放射式' | '对称式' | '适合纹样' | '连续纹样'
  culturalNotes: {
    zh: string
    en: string
    ja: string
  }
  relatedPatterns: string[]
  svgPreview: string
}

export type PatternCategory = Pattern['category']
