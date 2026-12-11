<script setup lang="ts">
/* ================================================================
   ArAnchor：明信片图像锚定（mind-ar Controller + 自有 three 管线）
   不用官方 MindARThree——它引用 three r152 已删的 sRGBEncoding。
   这里只取 Controller 的位姿输出（纯 tfjs），渲染完全由本项目控制，
   与 Pattern3D 共用同一套 SVG→3D 与纸感灯光。
   坐标约定（沿用 mind-ar postMatrix）：锚点局部空间以明信片中心为原点，
   1 个单位 = 明信片宽度，z 轴从纸面指向观者。
   ================================================================ */
import { onUnmounted, ref, watch } from 'vue'
import type { Group, Matrix4, PerspectiveCamera, Scene, WebGLRenderer } from 'three'
import type { Controller } from 'mind-ar/dist/mindar-image.prod.js'
import { loadThree } from '@/core/ar-loader'
import { useSvgTo3D } from '@/composables/useSvgTo3D'
import { usePapercutScene, type PapercutLights } from '@/composables/usePapercutScene'
import { compileTrackTarget } from '@/core/ar-track'

const props = defineProps<{
  svgString: string
  video: HTMLVideoElement
  /** 追踪目标图（明信片正面，与实物同源）；null 表示还在生成 */
  target: HTMLCanvasElement | null
  lightbox?: boolean
}>()

const emit = defineEmits<{
  status: [text: string]
  failed: [reason: string]
}>()

const container = ref<HTMLDivElement>()
/** 追踪到明信片才显示纹样；用于父级隐藏引导文案 */
const tracking = ref(false)

const { svgStringToGroup } = useSvgTo3D()
const { setupLighting } = usePapercutScene()

let renderer: WebGLRenderer | null = null
let scene: Scene | null = null
let camera: PerspectiveCamera | null = null
let controller: Controller | null = null
let anchor: Group | null = null // 位姿由 controller 直接写 matrix
let lift: Group | null = null // 离纸升起
let spin: Group | null = null // 自转
let pattern: Group | null = null
let lights: PapercutLights | null = null
let postMatrix: Matrix4 | null = null
let resizeOb: ResizeObserver | null = null
let disposed = false

/** 升起动画进度 0→1，逐帧推进，不引额外动画库 */
let rise = 0
let lastT = 0

const inkColor = () => (props.lightbox ? '#fff4e0' : '#14161A')

function disposeGroup(group: Group | null) {
  if (!group) return
  group.parent?.remove(group)
  group.traverse((obj) => {
    const mesh = obj as import('three').Mesh
    if (mesh.isMesh) {
      mesh.geometry?.dispose()
      const mat = mesh.material
      Array.isArray(mat) ? mat.forEach((m) => m.dispose()) : mat?.dispose()
    }
  })
}

/** 纹样归一化到明信片宽度的 0.42，并对齐实物上纹样的位置（偏右） */
async function buildPattern(T: typeof import('three')) {
  const group = await svgStringToGroup(props.svgString, { color: inkColor() })
  const box = new T.Box3().setFromObject(group)
  const size = box.getSize(new T.Vector3())
  const maxDim = Math.max(size.x, size.y, 0.0001)
  const s = 0.42 / maxDim
  group.scale.multiplyScalar(s)
  return group
}

/** 相机参数换算：mind-ar 投影按整帧视频推导，页面是 cover 裁切，需按可见比例收 fov */
function syncCamera() {
  const el = container.value
  if (!el || !renderer || !camera || !controller) return
  const cw = el.clientWidth
  const ch = el.clientHeight
  const vw = props.video.videoWidth || controller.inputWidth
  const vh = props.video.videoHeight || controller.inputHeight
  if (!cw || !ch || !vw || !vh) return

  renderer.setSize(cw, ch)

  const proj = controller.getProjectionMatrix()
  // object-fit: cover —— 视频按较大比例铺满，纵向只看得到 ch/(vh*scale) 这一段
  const coverScale = Math.max(cw / vw, ch / vh)
  const visibleFracY = Math.min(1, ch / (vh * coverScale))
  camera.fov = (2 * Math.atan((1 / proj[5]) * visibleFracY) * 180) / Math.PI
  camera.aspect = cw / ch
  camera.near = proj[14] / (proj[10] - 1)
  camera.far = proj[14] / (proj[10] + 1)
  camera.updateProjectionMatrix()
}

async function init() {
  const el = container.value
  if (!el) return

  try {
    const T = await loadThree()
    if (disposed) return

    renderer = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.setSize(el.clientWidth, el.clientHeight)
    el.appendChild(renderer.domElement)

    scene = new T.Scene()
    camera = new T.PerspectiveCamera()

    anchor = new T.Group()
    anchor.visible = false
    anchor.matrixAutoUpdate = false // 位姿整体由 controller 的 worldMatrix 覆写
    lift = new T.Group()
    spin = new T.Group()
    anchor.add(lift)
    lift.add(spin)
    scene.add(anchor)

    pattern = await buildPattern(T)
    if (disposed) {
      disposeGroup(pattern)
      return
    }
    spin.add(pattern)
    lights = await setupLighting(scene, props.lightbox)

    // 等目标图就绪（父级正在画明信片正面）
    emit('status', '正在生成追踪目标…')
    const targetCanvas = await waitTarget()
    if (disposed || !targetCanvas) return

    emit('status', '正在编译追踪特征 0%')
    const buffer = await guardStall((bump) =>
      compileTrackTarget(targetCanvas, (p) => {
        bump()
        if (!disposed) emit('status', `正在编译追踪特征 ${Math.round(p)}%`)
      }),
    )
    if (disposed) return
    const { Controller: Ctor } = await import('mind-ar/dist/mindar-image.prod.js')
    controller = new Ctor({
      inputWidth: props.video.videoWidth,
      inputHeight: props.video.videoHeight,
      maxTrack: 1,
      warmupTolerance: 3, // 认得快一点
      missTolerance: 8, // 丢得慢一点，减少闪烁
      onUpdate: (data) => {
        if (data.type !== 'updateMatrix' || !anchor || !postMatrix) return
        const found = data.worldMatrix !== null
        if (found) {
          const m = new T.Matrix4()
          // worldMatrix 为列主序 16 项，fromArray 比直赋 elements 更安全
          m.fromArray(data.worldMatrix as number[])
          m.multiply(postMatrix)
          anchor.matrix.copy(m)
        }
        anchor.visible = found
        if (found !== tracking.value) {
          tracking.value = found
          if (!found) rise = 0
          emit('status', found ? '' : '把镜头对准明信片正面')
        }
      },
    })

    const { dimensions } = controller.addImageTargetsFromBuffer(buffer)
    const [mw, mh] = dimensions[0]
    // 与 MindARThree 一致：局部原点落在明信片中心，1 单位 = 明信片宽度
    postMatrix = new T.Matrix4().compose(
      new T.Vector3(mw / 2, mw / 2 + (mh - mw) / 2, 0),
      new T.Quaternion(),
      new T.Vector3(mw, mw, mw),
    )
    // 实物明信片上纹样偏右，锚定时对齐同一位置，观感才像「印的那朵立起来了」
    if (lift) lift.position.set(0.164, 0.008, 0)
    if (lift) lift.rotation.x = -0.34 // 略微后仰，转起来有厚度

    syncCamera()
    controller.dummyRun(props.video)
    controller.processVideo(props.video)
    emit('status', '把镜头对准明信片正面')

    lastT = performance.now()
    renderer.setAnimationLoop(() => {
      const now = performance.now()
      const dt = Math.min(0.05, (now - lastT) / 1000)
      lastT = now
      if (tracking.value && rise < 1) rise = Math.min(1, rise + dt / 0.9)
      if (lift) {
        // easeOutCubic：从纸面抬起 0 → 0.11 个明信片宽
        const e = 1 - Math.pow(1 - rise, 3)
        lift.position.z = 0.11 * e
      }
      if (spin && tracking.value) spin.rotation.z += dt * 0.5
      if (renderer && scene && camera) renderer.render(scene, camera)
    })

    resizeOb = new ResizeObserver(syncCamera)
    resizeOb.observe(el)
  } catch (e) {
    emit('failed', e instanceof Error ? e.message : '图像追踪初始化失败')
  }
}

/**
 * 编译看门狗：有进度就续命，连续 20s 没动静就判失败、走降级。
 * tfjs 的 nextFrame() 靠 requestAnimationFrame，页面切到后台就停摆，
 * 编译会永久挂在某个百分比上，必须有这道兜底，不能让界面干等。
 */
function guardStall(run: (bump: () => void) => Promise<Uint8Array>): Promise<Uint8Array> {
  return new Promise((resolve, reject) => {
    let timer = 0
    const bump = () => {
      clearTimeout(timer)
      timer = window.setTimeout(() => reject(new Error('特征编译停滞，请让页面保持在前台')), 20000)
    }
    bump()
    run(bump).then(
      (v) => {
        clearTimeout(timer)
        resolve(v)
      },
      (e) => {
        clearTimeout(timer)
        reject(e)
      },
    )
  })
}

/** 目标图由父级异步生成，最多等 15s */
function waitTarget(): Promise<HTMLCanvasElement | null> {
  if (props.target) return Promise.resolve(props.target)
  return new Promise((resolve) => {
    const timer = setTimeout(() => {
      stop()
      resolve(null)
      emit('failed', '追踪目标生成超时')
    }, 15000)
    const stop = watch(
      () => props.target,
      (t) => {
        if (!t) return
        clearTimeout(timer)
        stop()
        resolve(t)
      },
    )
  })
}

/** 换纹样只重建网格，追踪目标与 controller 不动（目标图由父级决定） */
watch([() => props.svgString, () => props.lightbox], async () => {
  if (!scene || !spin) return
  const T = await loadThree()
  const next = await buildPattern(T)
  if (disposed) {
    disposeGroup(next)
    return
  }
  disposeGroup(pattern)
  pattern = next
  spin.add(next)
  lights?.dispose()
  lights = await setupLighting(scene, props.lightbox)
})

const started = ref(false)
watch(
  container,
  (el) => {
    if (el && !started.value) {
      started.value = true
      void init()
    }
  },
  { immediate: true },
)

defineExpose({
  getCanvas: (): HTMLCanvasElement | null => renderer?.domElement ?? null,
})

onUnmounted(() => {
  disposed = true
  resizeOb?.disconnect()
  renderer?.setAnimationLoop(null)
  try {
    controller?.stopProcessVideo()
    controller?.dispose()
  } catch {
    /* worker 已随页面销毁 */
  }
  disposeGroup(pattern)
  lights?.dispose()
  renderer?.dispose()
  renderer?.domElement.remove()
  renderer = null
  scene = null
  camera = null
  controller = null
  anchor = null
  lift = null
  spin = null
  pattern = null
  lights = null
})
</script>

<template>
  <div ref="container" class="ar-anchor" :class="{ tracking }"></div>
</template>

<style scoped>
.ar-anchor { position: absolute; inset: 0; }
.ar-anchor :deep(canvas) { display: block; width: 100%; height: 100%; }
</style>
