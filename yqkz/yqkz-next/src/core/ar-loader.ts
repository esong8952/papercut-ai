/* ================================================================
   3D/AR 资源加载器：three 及 addons 全部动态 import 并缓存，
   保证主包零增量——仅在用户开启立体预览/AR 时加载（方案 §5.2 策略1）
   ================================================================ */

let threeMod: Promise<typeof import('three')> | null = null
let svgLoaderMod: Promise<typeof import('three/addons/loaders/SVGLoader.js')> | null = null
let orbitMod: Promise<typeof import('three/addons/controls/OrbitControls.js')> | null = null
let mergeMod: Promise<typeof import('three/addons/utils/BufferGeometryUtils.js')> | null = null

export function loadThree() {
  threeMod ??= import('three')
  return threeMod
}

export function loadSvgLoader() {
  svgLoaderMod ??= import('three/addons/loaders/SVGLoader.js')
  return svgLoaderMod
}

export function loadOrbitControls() {
  orbitMod ??= import('three/addons/controls/OrbitControls.js')
  return orbitMod
}

export function loadGeometryUtils() {
  mergeMod ??= import('three/addons/utils/BufferGeometryUtils.js')
  return mergeMod
}
