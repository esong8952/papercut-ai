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
