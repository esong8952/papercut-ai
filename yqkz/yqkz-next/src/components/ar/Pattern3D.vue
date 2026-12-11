<script setup lang="ts">
/* ================================================================
   Pattern3D：纹样立体预览 / AR 实景叠加共用渲染器
   three 全链路懒加载——组件只在用户开启立体预览时才被挂载，
   卸载时完整释放 renderer / geometry / material。
   overlay 模式：底色透明，摄像头画面从组件背后透上来即成实景叠加；
   同时开启 preserveDrawingBuffer，供 AR 页把「实景 + 纹样」合成为一张截图。
   ================================================================ */
import { onMounted, onUnmounted, ref, watch } from 'vue'
import type { Group, PerspectiveCamera, Scene, WebGLRenderer } from 'three'
import type { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { loadThree, loadOrbitControls } from '@/core/ar-loader'
import { useSvgTo3D } from '@/composables/useSvgTo3D'
import { usePapercutScene, type PapercutLights } from '@/composables/usePapercutScene'

const props = defineProps<{
  svgString: string
  /** 透光模式：暗底 + 暖白发光描边，与 2D 预览的透光观感一致 */
  lightbox?: boolean
  /** 实景叠加模式：透明底 + 可截图缓冲，交由外层铺摄像头画面 */
  overlay?: boolean
}>()

const container = ref<HTMLDivElement>()
const loading = ref(true)
const failed = ref(false)

const { svgStringToGroup } = useSvgTo3D()
const { setupLighting } = usePapercutScene()

let renderer: WebGLRenderer | null = null
let scene: Scene | null = null
let camera: PerspectiveCamera | null = null
let controls: OrbitControls | null = null
let patternGroup: Group | null = null
let lights: PapercutLights | null = null
let resizeOb: ResizeObserver | null = null
let disposed = false

const inkColor = () => (props.lightbox ? '#fff4e0' : '#14161A')

function disposeGroup(group: Group | null) {
  if (!group || !scene) return
  scene.remove(group)
  group.traverse((obj) => {
    const mesh = obj as import('three').Mesh
    if (mesh.isMesh) {
      mesh.geometry?.dispose()
      const mat = mesh.material
      Array.isArray(mat) ? mat.forEach((m) => m.dispose()) : mat?.dispose()
    }
  })
}

/** 换纹样 / 换透光模式时重建网格与灯光 */
async function rebuild() {
  if (!scene) return
  loading.value = true
  try {
    const group = await svgStringToGroup(props.svgString, { color: inkColor() })
    if (disposed) { disposeGroup(group); return }
    disposeGroup(patternGroup)
    lights?.dispose()
    patternGroup = group
    scene.add(group)
    lights = await setupLighting(scene, props.lightbox)
    failed.value = false
  } catch {
    failed.value = true
  } finally {
    loading.value = false
  }
}

async function init() {
  const el = container.value
  if (!el) return
  try {
    const T = await loadThree()
    const { OrbitControls: Controls } = await loadOrbitControls()
    if (disposed || !container.value) return

    renderer = new T.WebGLRenderer({
      antialias: true,
      alpha: true,
      // 合成截图要在 rAF 之外读像素，必须保留绘制缓冲（有性能代价，仅叠加模式开）
      preserveDrawingBuffer: props.overlay === true,
    })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.setSize(el.clientWidth, el.clientHeight)
    el.appendChild(renderer.domElement)

    scene = new T.Scene()
    // 纹样世界尺寸约 4.7（468px × 0.01），fov 40 在 z≈6.4 处正好满幅
    camera = new T.PerspectiveCamera(40, el.clientWidth / el.clientHeight, 0.1, 50)
    camera.position.set(0, 1.1, 6.2)

    controls = new Controls(camera, renderer.domElement)
    controls.enableDamping = true
    controls.dampingFactor = 0.08
    controls.enablePan = false
    controls.minDistance = 3
    controls.maxDistance = 12
    controls.autoRotate = true
    controls.autoRotateSpeed = 1.2
    // 用户上手后停掉自动旋转，交还控制权
    controls.addEventListener('start', () => { if (controls) controls.autoRotate = false })

    await rebuild()

    renderer.setAnimationLoop(() => {
      controls?.update()
      if (renderer && scene && camera) renderer.render(scene, camera)
    })

    resizeOb = new ResizeObserver(() => {
      const box = container.value
      if (!box || !renderer || !camera) return
      renderer.setSize(box.clientWidth, box.clientHeight)
      camera.aspect = box.clientWidth / box.clientHeight
      camera.updateProjectionMatrix()
    })
    resizeOb.observe(el)
  } catch {
    failed.value = true
    loading.value = false
  }
}

watch(() => props.svgString, () => { void rebuild() })
watch(() => props.lightbox, () => { void rebuild() })

onMounted(() => { void init() })

/** 供 AR 页做实景合成截图：取出 WebGL 画布本体 */
defineExpose({
  getCanvas: (): HTMLCanvasElement | null => renderer?.domElement ?? null,
})

onUnmounted(() => {
  disposed = true
  resizeOb?.disconnect()
  renderer?.setAnimationLoop(null)
  controls?.dispose()
  disposeGroup(patternGroup)
  lights?.dispose()
  renderer?.dispose()
  renderer?.domElement.remove()
  renderer = null; scene = null; camera = null; controls = null; patternGroup = null; lights = null
})
</script>

<template>
  <div ref="container" class="pattern-3d" :class="{ lightbox, overlay }">
    <div v-if="loading" class="p3d-status">正在雕琢立体纹样…</div>
    <div v-else-if="failed" class="p3d-status">3D 预览初始化失败（浏览器可能不支持 WebGL）</div>
    <p v-else-if="!overlay" class="p3d-hint">拖拽旋转 · 滚轮缩放</p>
  </div>
</template>

<style scoped>
.pattern-3d { position: absolute; inset: 0; background: var(--bg-card); }
.pattern-3d.lightbox { background: #141210; }
/* 叠加模式：底色全透，摄像头画面在组件之下 */
.pattern-3d.overlay, .pattern-3d.overlay.lightbox { background: transparent; }
.pattern-3d.overlay .p3d-status { color: #fff4e0; text-shadow: 0 1px 6px rgba(0, 0, 0, 0.55); }
.pattern-3d :deep(canvas) { display: block; width: 100%; height: 100%; }
.p3d-status {
  position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
  font-family: var(--font-cn); font-size: 12.5px; letter-spacing: 0.04em; color: var(--ink-3);
  pointer-events: none;
}
.p3d-hint {
  position: absolute; left: 0; right: 0; bottom: 10px; text-align: center;
  font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.04em; color: var(--ink-3);
  pointer-events: none;
}
.pattern-3d.lightbox .p3d-status, .pattern-3d.lightbox .p3d-hint { color: #8a8374; }
</style>
