/* ================================================================
   SVG 描边 → Three.js 3D 转换（AR集成方案 §2.1 修订版）
   项目纹样全部是 fill="none" + stroke 描边路径（见 pattern-renderer.ts），
   SVGLoader.createShapes() 只认 fill 会得到空结果，
   必须走 SVGLoader.pointsToStroke() 把描边三角化为带宽度的面。
   Phase 1 性能取向：全部几何体合并为单 mesh（一次 draw call），
   Phase 3 做逐层刻制动画时再按 data-layer 拆分。
   ================================================================ */
import type { Group } from 'three'
import { loadThree, loadSvgLoader, loadGeometryUtils } from '@/core/ar-loader'

export interface SvgTo3DOptions {
  /** 描边颜色（默认墨色，透光模式传暖白） */
  color?: string
  /** SVG 坐标 → 世界坐标缩放 */
  scale?: number
  /** 路径间微小 z 偏移，制造层叠刻痕感 */
  layerGap?: number
  /** 描边宽度放大系数（移动端可见性） */
  strokeBoost?: number
  /** 每段曲线取点数（越大越圆滑，面数越多） */
  curveDivisions?: number
}

/** SVGLoader 解析出的描边样式子集（userData.style 无类型导出） */
interface StrokeStyle {
  strokeWidth?: number
  strokeLineCap?: string
  strokeLineJoin?: string
  strokeMiterLimit?: number
}

export function useSvgTo3D() {
  /**
   * SVG 字符串 → 居中的 Group（内含单个合并 mesh）
   * 调用方负责 dispose：遍历 children 释放 geometry/material
   */
  async function svgStringToGroup(svgString: string, options: SvgTo3DOptions = {}): Promise<Group> {
    const {
      color = '#14161A',
      scale = 0.01,
      layerGap = 0.015,
      strokeBoost = 1.2,
      curveDivisions = 24,
    } = options

    const T = await loadThree()
    const { SVGLoader } = await loadSvgLoader()
    const { mergeGeometries } = await loadGeometryUtils()

    // clipPath 内的圆只是裁剪定义，SVGLoader 会当几何体解析，先剥掉
    const cleaned = svgString.replace(/<clipPath[\s\S]*?<\/clipPath>/g, '')
    const data = new SVGLoader().parse(cleaned)

    const geometries: import('three').BufferGeometry[] = []
    let pathIndex = 0

    for (const path of data.paths) {
      const style = (path.userData?.style ?? {}) as StrokeStyle
      const strokeStyle = {
        strokeWidth: (style.strokeWidth ?? 1) * strokeBoost,
        strokeLineCap: style.strokeLineCap ?? 'round',
        strokeLineJoin: style.strokeLineJoin ?? 'round',
        strokeMiterLimit: style.strokeMiterLimit ?? 4,
      }
      for (const subPath of path.subPaths) {
        const points = subPath.getPoints(curveDivisions)
        if (points.length < 2) continue
        const geometry = SVGLoader.pointsToStroke(points, strokeStyle as never)
        if (!geometry) continue
        // 路径间微小 z 层叠（合并前先烘焙进顶点）
        geometry.translate(0, 0, pathIndex * layerGap)
        geometries.push(geometry)
        pathIndex++
      }
    }

    const group = new T.Group()
    if (geometries.length === 0) return group

    const merged = mergeGeometries(geometries, false)
    geometries.forEach((g) => g.dispose())
    if (!merged) return group

    const material = new T.MeshStandardMaterial({
      color: new T.Color(color),
      roughness: 0.85, // 纸张粗糙度
      metalness: 0.0,
      side: T.DoubleSide,
      transparent: true, // 后续 GSAP opacity 动画必需
    })
    group.add(new T.Mesh(merged, material))

    // SVG Y 轴向下 → 翻转；再按包围盒把纹样挪到原点居中
    group.scale.set(scale, -scale, scale)
    const box = new T.Box3().setFromObject(group)
    const center = box.getCenter(new T.Vector3())
    group.position.sub(center)

    return group
  }

  return { svgStringToGroup }
}
