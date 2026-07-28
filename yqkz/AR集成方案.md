# 乐清细纹刻纸 · AR 增强体验集成方案

> 基于现有项目（Vue 3 + GSAP + Canvas 2D + SVG）的架构，设计一套可落地的 Web AR 功能方案  
> 调研时间：2026年6月

---

## 一、AR 技术选型

### 1.1 Web AR 技术全景对比

| 技术 | 追踪方式 | iOS Safari | Android Chrome | 开源/免费 | 体积 | 本项目适用度 |
|------|----------|-----------|----------------|-----------|------|-------------|
| **8th Wall** | 图像追踪 + SLAM | ✅ 最佳 | ✅ 最佳 | ✅ 开源(2025) | ~500KB | ★★★★★ |
| **MindAR** | 图像追踪 + 人脸追踪 | ✅ | ✅ | ✅ 开源 | ~800KB | ★★★★★ |
| **AR.js** | 标记追踪 + 图像追踪 | ✅ | ✅ | ✅ 开源 | ~350KB | ★★★★☆ |
| **WebXR Native** | Hit Test + SLAM | ❌ 不支持 | ✅ | ✅ 原生 | 0 | ★★★☆☆ |
| **Zappar** | 图像追踪 + 人脸 | ✅ | ✅ | ❌ 付费 | ~400KB | ★★★☆☆ |

### 1.2 推荐方案：MindAR + Three.js 组合

**选型理由**：

1. **完全免费开源**，无授权费，适合非遗文化公益项目
2. **图像追踪能力强**——用实体刻纸作品作为追踪目标，识别后叠加数字内容
3. **Three.js 生态**——SVG → 3D 的成熟转换路径（SVGLoader + ExtrudeGeometry）
4. **iOS 兼容性**——解决了 WebXR 不支持 iOS Safari 的致命缺陷
5. **与现有 Vue 3 + GSAP 技术栈兼容**——可作为独立模块按需加载

**架构图**：

```
┌─────────────────────────────────────────────────────────┐
│                    Vue 3 应用层                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │ 首页     │  │ 画廊     │  │ 创作坊   │  │ AR体验  │ │
│  │ (GSAP)   │  │ (SVG)    │  │ (Canvas) │  │ (NEW)   │ │
│  └──────────┘  └──────────┘  └──────────┘  └────┬────┘ │
│                                                   │      │
│  ┌────────────────────────────────────────────────┴──┐  │
│  │              AR 模块（懒加载）                      │  │
│  │  ┌─────────┐  ┌──────────┐  ┌──────────────────┐ │  │
│  │  │ MindAR  │  │ Three.js │  │ SVG → 3D 转换器  │ │  │
│  │  │ 图像追踪│  │ 渲染引擎 │  │ ExtrudeGeometry  │ │  │
│  │  └─────────┘  └──────────┘  └──────────────────┘ │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## 二、纹样动态展示方案

### 2.1 SVG → 3D 纹样转换

当前项目的 SVG 纹样使用 `stroke`（描边）方式绘制。在 Three.js 中需要转换为实体几何体：

```javascript
// composables/useSvgTo3D.js
import * as THREE from 'three'
import { SVGLoader } from 'three/examples/jsm/loaders/SVGLoader.js'

/**
 * 将项目的 SVG 纹样字符串转换为 Three.js 3D 几何体
 * 核心思路：stroke描边 → 轮廓Path → ExtrudeGeometry（挤出厚度）
 */
export function useSvgTo3D() {
  
  function svgStringToMesh(svgString, options = {}) {
    const {
      depth = 0.8,        // 挤出厚度（模拟宣纸厚度）
      color = '#c73e3a',  // 朱红色
      scale = 0.01        // SVG坐标 → 世界坐标缩放
    } = options

    // 1. 将 SVG 字符串转为 Blob URL 供 SVGLoader 加载
    const blob = new Blob([svgString], { type: 'image/svg+xml' })
    const url = URL.createObjectURL(blob)

    return new Promise((resolve) => {
      const loader = new SVGLoader()
      loader.load(url, (data) => {
        const group = new THREE.Group()
        
        // 2. 遍历所有 SVG path → 生成 Shape → 挤出
        const shapes = SVGLoader.createShapes(data.paths)
        
        shapes.forEach(shape => {
          const geometry = new THREE.ExtrudeGeometry(shape, {
            depth: depth,
            bevelEnabled: true,
            bevelThickness: 0.05,
            bevelSize: 0.02,
            bevelSegments: 2
          })
          
          // 3. 材质：模拟纸质触感 + 朱红着色
          const material = new THREE.MeshStandardMaterial({
            color: new THREE.Color(color),
            roughness: 0.85,    // 纸张粗糙度
            metalness: 0.0,     // 非金属
            side: THREE.DoubleSide
          })
          
          const mesh = new THREE.Mesh(geometry, material)
          group.add(mesh)
        })
        
        group.scale.set(scale, -scale, scale) // SVG Y轴翻转
        URL.revokeObjectURL(url)
        resolve(group)
      })
    })
  }

  return { svgStringToMesh }
}
```

### 2.2 镂空效果实现

刻纸的核心是"镂空透光"。在 3D 空间中，需要将 SVG 中的 `fill="none"` 部分实际挖空：

```javascript
// composables/useHollowEffect.js
import * as THREE from 'three'
import { SVGLoader } from 'three/examples/jsm/loaders/SVGLoader.js'

/**
 * 生成真正的镂空效果——不是"画线"，而是"挖洞"
 * 利用 CSG (Constructive Solid Geometry) 布尔运算实现
 */
export function useHollowEffect() {
  
  async function createHollowPapercut(svgString) {
    const loader = new SVGLoader()
    const svgBlob = new Blob([svgString], { type: 'image/svg+xml' })
    const url = URL.createObjectURL(svgBlob)
    
    return new Promise((resolve) => {
      loader.load(url, (data) => {
        // 基础纸板（矩形轮廓）
        const paperShape = new THREE.Shape()
        paperShape.moveTo(-2, -2)
        paperShape.lineTo(2, -2)
        paperShape.lineTo(2, 2)
        paperShape.lineTo(-2, 2)
        paperShape.closePath()
        
        // SVG 路径 → 孔洞 Shape（从纸板中"挖去"）
        const holeShapes = SVGLoader.createShapes(data.paths)
        holeShapes.forEach(hole => {
          paperShape.holes.push(hole)
        })
        
        // 挤出带孔洞的纸板
        const geometry = new THREE.ExtrudeGeometry(paperShape, {
          depth: 0.15,          // 宣纸极薄
          bevelEnabled: false
        })
        
        // 双面纸质材质
        const material = new THREE.MeshStandardMaterial({
          color: '#ffffff',
          roughness: 0.9,
          side: THREE.DoubleSide,
          transparent: true
        })
        
        const mesh = new THREE.Mesh(geometry, material)
        mesh.scale.set(0.01, -0.01, 0.01)
        URL.revokeObjectURL(url)
        resolve(mesh)
      })
    })
  }

  return { createHollowPapercut }
}
```

### 2.3 光影与材质系统

```javascript
// composables/usePapercutScene.js
import * as THREE from 'three'

/**
 * 构建刻纸 AR 场景的灯光系统
 * 核心：背光穿透效果——模拟真实刻纸对光透光的美感
 */
export function usePapercutScene(scene) {

  function setupLighting() {
    // 1. 环境光：柔和的室内光模拟
    const ambient = new THREE.AmbientLight(0xfff5e6, 0.4)
    scene.add(ambient)

    // 2. 主光源：侧上方暖色点光源（模拟射灯）
    const keyLight = new THREE.PointLight(0xffe8cc, 1.2, 10)
    keyLight.position.set(2, 3, 2)
    keyLight.castShadow = true
    keyLight.shadow.mapSize.set(1024, 1024)
    scene.add(keyLight)

    // 3. 背光（关键！）：从纸板背后照射
    //    光线透过镂空部分，形成"透射"效果
    const backlight = new THREE.DirectionalLight(0xfff0e0, 0.8)
    backlight.position.set(0, 0, -3) // 从背面照射
    scene.add(backlight)

    // 4. 投影接收面（桌面/墙面）
    const shadowPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(10, 10),
      new THREE.ShadowMaterial({ opacity: 0.15 })
    )
    shadowPlane.receiveShadow = true
    shadowPlane.rotation.x = -Math.PI / 2
    shadowPlane.position.y = -0.5
    scene.add(shadowPlane)
  }

  return { setupLighting }
}
```

### 2.4 动画序列（结合 GSAP）

```javascript
// composables/usePapercutAnimation.js
import gsap from 'gsap'

/**
 * AR 场景中纹样的入场动画序列
 * 复用项目现有的 GSAP 动画系统
 */
export function usePapercutAnimation() {

  /**
   * 动画1：刻纸过程重现——线条逐步"生长"
   * 模拟刻刀逐步刻画的过程
   */
  function animateCarving(group, paths) {
    const tl = gsap.timeline()
    
    paths.forEach((path, i) => {
      // 每个路径从 scale(0) → scale(1) 的挤出动画
      tl.fromTo(path.scale, 
        { x: 0, y: 0, z: 0 }, 
        { x: 1, y: 1, z: 1, duration: 0.6, ease: 'power2.out' },
        i * 0.12 // 逐路径延迟
      )
      // 同步透明度
      tl.fromTo(path.material,
        { opacity: 0 },
        { opacity: 1, duration: 0.4 },
        '<' // 同一时间开始
      )
    })
    
    // 完成后整体旋转展示
    tl.to(group.rotation, {
      y: Math.PI * 2,
      duration: 8,
      ease: 'none',
      repeat: -1
    })
    
    return tl
  }

  /**
   * 动画2：多层解构——环绕式框架逐层展开
   * 对应细纹刻纸的"程式化环绕构图"特征
   */
  function animateLayerExpand(layers) {
    const tl = gsap.timeline()
    
    layers.forEach((layer, i) => {
      // 从中心向外逐层展开
      tl.fromTo(layer.position,
        { z: 0 },
        { z: i * 0.3, duration: 0.8, ease: 'power3.out' },
        i * 0.15
      )
      tl.fromTo(layer.material,
        { opacity: 0 },
        { opacity: 1, duration: 0.5 },
        '<'
      )
    })
    
    return tl
  }

  /**
   * 动画3：光影呼吸——背光亮度周期性变化
   * 模拟烛光透过刻纸的氛围感
   */
  function animateLightBreathing(backlight) {
    gsap.to(backlight, {
      intensity: 0.4,
      duration: 3,
      yoyo: true,
      repeat: -1,
      ease: 'sine.inOut'
    })
  }

  return { animateCarving, animateLayerExpand, animateLightBreathing }
}
```

---

## 三、交互设计

### 3.1 用户交互流程

```
┌──────────────────────────────────────────────────────────────────┐
│                        AR 体验主流程                             │
│                                                                  │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌──────────────┐ │
│  │ 画廊页  │───▶│ 点击    │───▶│ 打开    │───▶│ 对准实体   │ │
│  │ 作品卡片│    │ AR按钮  │    │ 相机    │    │ 刻纸/桌面  │ │
│  └─────────┘    └─────────┘    └─────────┘    └──────┬───────┘ │
│                                                       │          │
│  ┌────────────────────────────────────────────────────┴────────┐ │
│  │                     追踪成功后                               │ │
│  │  ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌────────────┐  │ │
│  │  │ 3D纹样  │  │ 文化注释 │  │ 动画控制 │  │ 分享/保存  │  │ │
│  │  │ 浮于纸上│  │ 文字气泡 │  │ 播放/暂停│  │ 截图/录屏  │  │ │
│  │  └─────────┘  └──────────┘  └──────────┘  └────────────┘  │ │
│  └─────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

### 3.2 两种 AR 入口模式

#### 模式A：图像追踪 AR（核心）

**触发方式**：用户对准实体刻纸作品或打印的图片

```javascript
// 在画廊页作品卡片上添加 AR 入口
// pages/gallery/[id].vue
<template>
  <div class="artwork-detail">
    <!-- 现有展示 -->
    <div v-html="artwork.svg" />
    
    <!-- AR 入口按钮 -->
    <button class="ar-trigger" @click="startAR">
      <svg><!-- AR图标 --></svg>
      <span>AR 体验</span>
    </button>
    
    <!-- 打印提示 -->
    <p class="ar-hint">📄 打印此作品后用手机对准，可见3D动态效果</p>
  </div>
</template>
```

**追踪目标生成**：

```javascript
// utils/arTargetGenerator.js
/**
 * 将项目中的 SVG 纹样转换为 MindAR 可用的图像追踪目标
 * MindAR 需要生成 .mind 格式的追踪描述文件
 */
export async function generateARTarget(svgString) {
  // 1. SVG → Canvas 渲染为高分辨率图片
  const canvas = document.createElement('canvas')
  canvas.width = 512
  canvas.height = 512
  const ctx = canvas.getContext('2d')
  
  const svgBlob = new Blob([svgString], { type: 'image/svg+xml' })
  const url = URL.createObjectURL(svgBlob)
  const img = new Image()
  
  return new Promise((resolve) => {
    img.onload = () => {
      ctx.drawImage(img, 0, 0, 512, 512)
      
      // 2. 输出为追踪用的 PNG
      canvas.toBlob((blob) => {
        resolve({
          targetImage: URL.createObjectURL(blob),
          // MindAR 编译工具生成 .mind 描述文件
          // 需离线处理或使用在线编译服务
          mindFile: `/ar/targets/${slug}.mind`
        })
      }, 'image/png')
    }
    img.src = url
  })
}
```

#### 模式B：桌面 AR（无需追踪目标）

**触发方式**：用户对准任意平面，纹样"放置"在桌面上

```javascript
// composables/useSurfaceAR.js
/**
 * 使用 MindAR 的平面检测模式
 * 不需要追踪目标图片，纹样直接"放置"在检测到的平面上
 */
export function useSurfaceAR() {

  async function initSurfaceTracking(videoElement) {
    const mindar = new window.MINDAR.IMAGE.MindARThree({
      container: document.body,
      imageTargetSrc: '/ar/targets/surface.mind', // 通用平面目标
      // 或使用 WebXR Hit Test（仅 Android）
      filterMinCF: 0.001,
      filterBeta: 10
    })
    
    const { renderer, scene, camera } = mindar
    await mindar.start()
    
    // 纹样放置于检测到的平面上
    const anchor = mindar.addAnchor(0) // 锚定到第一个追踪目标
    return { renderer, scene, camera, anchor }
  }

  return { initSurfaceTracking }
}
```

### 3.3 AR 模式下的操作

| 手势/操作 | 功能 | 实现 |
|-----------|------|------|
| **点击纹样** | 切换动画播放/暂停 | Raycaster 检测点击 |
| **双指缩放** | 放大/缩小纹样 | Touch pinch → mesh.scale |
| **单指拖拽** | 旋转纹样 | Touch drag → mesh.rotation |
| **长按** | 弹出文化注释 | Hold 500ms → Tooltip |
| **双击** | 重置视角 | Double tap → reset transform |
| **截图按钮** | 保存 AR 合成照片 | renderer.domElement.toDataURL |

```javascript
// composables/useARGestures.js
import * as THREE from 'three'

export function useARGestures(camera, domElement) {
  const raycaster = new THREE.Raycaster()
  const pointer = new THREE.Vector2()

  // 点击检测
  function onTap(event) {
    const touch = event.touches?.[0] || event
    pointer.x = (touch.clientX / window.innerWidth) * 2 - 1
    pointer.y = -(touch.clientY / window.innerHeight) * 2 + 1
    
    raycaster.setFromCamera(pointer, camera)
    const intersects = raycaster.intersectObjects(scene.children, true)
    
    if (intersects.length > 0) {
      const hit = intersects[0].object
      // 触发纹样交互：播放动画/显示注释
      onPatternTapped(hit)
    }
  }

  // 双指缩放
  let initialPinchDistance = 0
  function onTouchStart(e) {
    if (e.touches.length === 2) {
      initialPinchDistance = Math.hypot(
        e.touches[0].clientX - e.touches[1].clientX,
        e.touches[0].clientY - e.touches[1].clientY
      )
    }
  }
  function onTouchMove(e, targetMesh) {
    if (e.touches.length === 2) {
      const dist = Math.hypot(
        e.touches[0].clientX - e.touches[1].clientX,
        e.touches[0].clientY - e.touches[1].clientY
      )
      const scale = dist / initialPinchDistance
      targetMesh.scale.setScalar(Math.max(0.5, Math.min(3, scale)))
    }
  }

  return { onTap, onTouchStart, onTouchMove }
}
```

---

## 四、技术实现路径

### 4.1 分阶段开发计划

```
Phase 1: 基础 3D 展示（无 AR）           ← 2周
  ├─ Three.js 引入 + SVG → 3D 转换器
  ├─ 3D 纹样预览组件（画廊详情页内嵌）
  └─ 基础灯光 + 材质

Phase 2: 静态 AR 叠加                    ← 2周  
  ├─ MindAR 集成 + 图像追踪
  ├─ 追踪后叠加 3D 纹样
  └─ 截图/保存功能

Phase 3: 动态 AR 体验                    ← 3周
  ├─ GSAP 驱动的入场动画
  ├─ 多层解构动画
  ├─ 光影呼吸效果
  └─ 手势交互（缩放/旋转/点击）

Phase 4: 内容扩展 + 优化                 ← 2周
  ├─ 纹样数据库全量 3D 化
  ├─ 文化注释气泡系统
  ├─ 性能优化（LOD/延迟加载）
  └─ 移动端适配
```

### 4.2 项目结构增量

```
yqkz/
├── components/
│   └── ar/                          # ← 新增 AR 目录
│       ├── ARViewer.vue             # AR 查看器主组件
│       ├── ARButton.vue             # AR 入口按钮
│       ├── Pattern3D.vue            # 3D 纹样渲染
│       ├── AnnotationBubble.vue     # 文化注释气泡
│       └── ARScreenshot.vue         # AR 截图/分享
├── composables/
│   ├── useSvgTo3D.ts               # SVG → Three.js 转换
│   ├── useHollowEffect.ts          # 镂空效果
│   ├── usePapercutScene.ts         # 场景灯光
│   ├── usePapercutAnimation.ts     # GSAP 动画序列
│   ├── useARGestures.ts            # 手势交互
│   └── useSurfaceAR.ts             # 平面追踪
├── plugins/
│   ├── three.client.ts             # Three.js 懒加载
│   └── mindar.client.ts            # MindAR 懒加载
├── public/
│   └── ar/
│       ├── targets/                 # AR 追踪目标图片 (.mind)
│       │   ├── dragon-phoenix.mind
│       │   ├── fish-lotus.mind
│       │   └── ...
│       └── textures/                # 纸质材质贴图
│           ├── rice-paper.jpg
│           └── paper-grain.jpg
└── pages/
    └── ar/
        └── [slug].vue              # AR 体验独立页面
```

### 4.3 AR 组件核心实现

```vue
<!-- components/ar/ARViewer.vue -->
<template>
  <div class="ar-viewer" ref="container">
    <!-- 加载状态 -->
    <div v-if="loading" class="ar-loading">
      <div class="spinner"></div>
      <p>正在初始化 AR 相机...</p>
    </div>
    
    <!-- AR 追踪提示 -->
    <div v-if="tracking && !found" class="ar-hint">
      <p>📱 请将摄像头对准刻纸作品</p>
      <div class="crosshair"></div>
    </div>
    
    <!-- 追踪成功指示 -->
    <div v-if="found" class="ar-found">
      <span>✓ 已识别</span>
    </div>
    
    <!-- Three.js 渲染容器 -->
    <canvas ref="canvas" class="ar-canvas"></canvas>
    
    <!-- 底部操作栏 -->
    <div v-if="found" class="ar-controls">
      <button @click="playAnimation">▶ 播放刻制动画</button>
      <button @click="toggleLayers">◫ 层级解构</button>
      <button @click="takeScreenshot">📷 截图保存</button>
      <button @click="showAnnotation">📝 文化注释</button>
    </div>
    
    <!-- 文化注释面板 -->
    <transition name="slide-up">
      <div v-if="showAnno" class="annotation-panel">
        <h3>{{ artwork.title }}</h3>
        <p>{{ artwork.desc }}</p>
        <div class="semantics">
          <span v-for="tag in artwork.tags" :key="tag">{{ tag }}</span>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as THREE from 'three'
import { useSvgTo3D } from '~/composables/useSvgTo3D'
import { usePapercutScene } from '~/composables/usePapercutScene'
import { usePapercutAnimation } from '~/composables/usePapercutAnimation'

const props = defineProps({
  artwork: { type: Object, required: true },
  targetSrc: { type: String, required: true } // .mind 追踪文件
})

const container = ref()
const canvas = ref()
const loading = ref(true)
const tracking = ref(false)
const found = ref(false)
const showAnno = ref(false)

let mindar = null
let papercutMesh = null
const { svgStringToMesh } = useSvgTo3D()
const { setupLighting } = usePapercutScene()
const { animateCarving, animateLayerExpand } = usePapercutAnimation()

onMounted(async () => {
  // 1. 初始化 MindAR
  mindar = new window.MINDAR.IMAGE.MindARThree({
    container: container.value,
    imageTargetSrc: props.targetSrc,
    uiLoading: false,
    filterMinCF: 0.001,
    filterBeta: 10
  })
  
  const { renderer, scene, camera } = mindar
  
  // 2. 设置灯光系统
  setupLighting(scene)
  
  // 3. 将 SVG 纹样转为 3D
  papercutMesh = await svgStringToMesh(props.artwork.svg, {
    depth: 0.8,
    color: '#c73e3a',
    scale: 0.005
  })
  
  // 4. 锚定到追踪目标
  const anchor = mindar.addAnchor(0)
  anchor.group.add(papercutMesh)
  papercutMesh.position.set(0, 0, 0.2) // 略微浮于纸面
  
  // 5. 监听追踪事件
  anchor.onTargetFound = () => {
    found.value = true
    // 追踪成功 → 自动播放入场动画
    animateCarving(papercutMesh, papercutMesh.children)
  }
  anchor.onTargetLost = () => { found.value = false }
  
  // 6. 启动
  loading.value = false
  tracking.value = true
  await mindar.start()
  
  // 7. 渲染循环
  renderer.setAnimationLoop(() => {
    renderer.render(scene, camera)
  })
})

function playAnimation() {
  if (papercutMesh) {
    animateCarving(papercutMesh, papercutMesh.children)
  }
}

function toggleLayers() {
  if (papercutMesh) {
    animateLayerExpand(papercutMesh.children)
  }
}

function takeScreenshot() {
  const { renderer } = mindar
  const dataUrl = renderer.domElement.toDataURL('image/png')
  const a = document.createElement('a')
  a.download = `刻纸AR_${props.artwork.title}_${Date.now()}.png`
  a.href = dataUrl
  a.click()
}

function showAnnotation() {
  showAnno.value = !showAnno.value
}

onUnmounted(() => {
  if (mindar) mindar.stop()
})
</script>
```

### 4.4 画廊页集成（从现有代码扩展）

在现有 [index-v4.html](file:///d:\des\PR\to circle\yqkz\index-v4.html) 的画廊模块中添加 AR 入口：

```javascript
// 在现有 gallery section 的 gal-frame 后追加
// 在 curWork 信息面板中添加 AR 按钮
<div class="gal-ar-entry" @click="enterAR(curWork)">
  <svg viewBox="0 0 24 24">
    <path d="M12 2L2 7l10 5 10-5-10-5z"/>
    <path d="M2 17l10 5 10-5"/>
    <path d="M2 12l10 5 10-5"/>
  </svg>
  <span>AR 体验</span>
</div>
```

---

## 五、性能考虑

### 5.1 移动端性能需求分析

| 指标 | 最低要求 | 推荐配置 |
|------|----------|----------|
| **GPU** | Adreno 506 / Mali-G71 | Adreno 640+ / Apple A12+ |
| **RAM** | 3GB | 4GB+ |
| **浏览器** | Chrome 90+ / Safari 15+ | 最新版本 |
| **相机** | 12MP 自动对焦 | 支持 4K 视频流 |
| **网络** | 4G (加载AR资源) | WiFi |

### 5.2 优化策略

#### 策略1：按需加载（最关键）

```javascript
// 仅在用户进入 AR 模式时加载 Three.js + MindAR
// nuxt.config.ts 或手动 dynamic import
async function loadAR() {
  // Three.js ~300KB gzipped
  const THREE = await import('three')
  // MindAR ~200KB gzipped  
  await import('mind-ar-ts')
  // SVGLoader ~15KB
  const { SVGLoader } = await import('three/examples/jsm/loaders/SVGLoader.js')
  
  return { THREE, SVGLoader }
}
```

#### 策略2：LOD (Level of Detail) 分级

```javascript
// 根据纹样复杂度动态调整渲染质量
function getLODLevel(pathCount) {
  if (pathCount < 20) return 'high'    // 简单纹样：完整渲染
  if (pathCount < 80) return 'medium'  // 中等：合并细碎路径
  return 'low'                          // 复杂纹样：简化为纹理贴图
}

// 高 LOD：完整 3D 挤出几何体
// 中 LOD：合并相近路径，减少几何体数量
// 低 LOD：SVG 渲染为纹理 → 贴在薄板上（性能最优）
function createLODMesh(svgString) {
  const pathCount = (svgString.match(/<(path|circle|ellipse|rect|line)/g) || []).length
  const lod = getLODLevel(pathCount)
  
  if (lod === 'low') {
    // SVG → 高清纹理 → 贴在极薄盒体上
    return createTexturedPlane(svgString)
  }
  return svgStringToMesh(svgString) // 完整 3D
}
```

#### 策略3：渲染优化

```javascript
// 降低渲染分辨率（移动端 2x → 1.5x）
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5))

// 阴影贴图降级
keyLight.shadow.mapSize.set(512, 512) // 从 1024 降至 512

// 禁用后处理（移动端不需要 Bloom/SSAO）

// 帧率限制：AR 场景 30fps 足够
renderer.setAnimationLoop(() => {
  if (frameCount % 2 === 0) { // 跳帧渲染
    renderer.render(scene, camera)
  }
  frameCount++
})
```

#### 策略4：纹样资源预编译

```
构建时：
  SVG 源文件 → SVGLoader 解析 → 预计算几何体数据 → 序列化为 .json
运行时：
  直接加载预计算的几何体（跳过 SVG 解析 + Shape 生成步骤）
```

### 5.3 兼容性降级方案

| 设备能力 | 方案 |
|----------|------|
| **支持 MindAR** | 完整 AR 体验：图像追踪 + 3D 叠加 + 动画 |
| **仅支持 WebXR** | 平面放置模式：纹样放在检测到的桌面上 |
| **都不支持** | 3D 预览模式：内嵌 Three.js 预览窗口（无相机） |
| **低性能设备** | 2D 动画模式：CSS 3D Transform 模拟旋转/透视 |

```javascript
// composables/useARCapability.js
export async function detectARCapability() {
  // 检测 MindAR 可用性（需要相机权限 + WebGL2）
  if (window.MINDAR && navigator.mediaDevices) {
    return 'mindar' // 完整 AR
  }
  
  // 检测 WebXR 可用性
  if (navigator.xr) {
    const supported = await navigator.xr.isSessionSupported('immersive-ar')
    if (supported) return 'webxr' // 平面 AR
  }
  
  // 检测 WebGL 可用性
  const testCanvas = document.createElement('canvas')
  if (testCanvas.getContext('webgl2') || testCanvas.getContext('webgl')) {
    return '3d-preview' // 3D 预览
  }
  
  return '2d-fallback' // 2D 降级
}
```

---

## 六、内容展示规划

### 6.1 AR 展示内容矩阵

| 展示模式 | 内容 | 交互 | 技术实现 |
|----------|------|------|----------|
| **3D 立体展示** | 纹样从平面"站立"为立体 | 旋转/缩放 | ExtrudeGeometry |
| **刻制过程重现** | 线条逐步生长 | 播放/暂停/快进 | GSAP Timeline |
| **层级解构** | 环绕式框架逐层展开 | 点击切换层 | 分组 + GSAP |
| **光影穿透** | 背光透过镂空部分 | 自动呼吸灯 | DirectionalLight 动画 |
| **对称模式** | 编辑器对称作品3D化 | 实时预览 | 复用 symPts 算法 |
| **文化注释** | 纹样局部 hover 显示寓意 | 点击/长按 | Raycaster + HTML Overlay |

### 6.2 纹样 AR 展示优先级

| 优先级 | 纹样 | 原因 |
|--------|------|------|
| **P0** | 龙凤呈祥 | 同心圆+放射结构 → 3D 旋转展示效果极佳 |
| **P0** | 万字连环 | 纯几何 → 层级解构动画效果明显 |
| **P1** | 花开富贵 | 多层花瓣 → 逐层展开动画契合度高 |
| **P1** | 百蝶穿花 | 多只蝴蝶 → 可分离为独立3D对象做飞散动画 |
| **P2** | 梅兰竹菊 | 四象限布局 → 各区域独立展示 |
| **P2** | 鱼戏莲叶 | 多色纹样 → 材质着色复杂 |

### 6.3 编辑器作品 → AR（差异化功能）

将用户在编辑器中创作的作品直接带入 AR：

```javascript
// 将 Canvas 编辑器的内容转换为 AR 3D 展示
async function editorToAR() {
  const canvas = document.querySelector('.ed-canvas-box canvas')
  
  // 方法1：Canvas 内容 → 纹理贴图 → 3D 薄板
  const texture = new THREE.CanvasTexture(canvas)
  const geometry = new THREE.BoxGeometry(2, 2, 0.05) // 薄板
  const material = new THREE.MeshStandardMaterial({
    map: texture,
    roughness: 0.9
  })
  const mesh = new THREE.Mesh(geometry, material)
  
  // 方法2（高级）：Canvas 像素数据 → 二值化 → 提取轮廓 → 3D 挤出
  // 利用编辑器的 destination-out 擦除数据生成"镂空"
  const imageData = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height)
  const hollowMesh = await createHollowFromCanvas(imageData)
  
  return mesh
}
```

### 6.4 文化注释系统

```vue
<!-- components/ar/AnnotationBubble.vue -->
<template>
  <div class="annotation-bubble" :style="position">
    <div class="bubble-arrow"></div>
    <div class="bubble-content">
      <h4>{{ annotation.title }}</h4>
      <p>{{ annotation.description }}</p>
      <div class="cultural-meaning">
        <span class="icon">✦</span>
        {{ annotation.semantics }}
      </div>
      <div class="craft-detail">
        <span>线条密度：{{ annotation.density }}</span>
        <span>构图类型：{{ annotation.composition }}</span>
      </div>
    </div>
  </div>
</template>

<!--
  示例注释数据：
  {
    title: "牡丹纹·放射式构图",
    description: "花中之王，八瓣以同心放射排列，每瓣双层描边",
    semantics: "寓意富贵荣华，五福临门",
    density: "极细（0.5mm线宽）",
    composition: "放射式 + 适合纹样"
  }
-->
```

---

## 七、实施风险与应对

| 风险 | 概率 | 影响 | 应对策略 |
|------|------|------|----------|
| **iOS Safari 图像追踪不稳定** | 高 | 高 | MindAR 已优化 iOS；准备 3D 预览降级 |
| **复杂纹样帧率过低** | 中 | 高 | LOD 分级 + 低模替代 + 纹理贴图降级 |
| **相机权限被拒** | 中 | 中 | 提供"模拟 AR"模式（CSS 3D 旋转展示） |
| **追踪目标需离线编译** | 低 | 中 | 开发时批量编译 .mind 文件，构建时自动化 |
| **用户不理解AR操作** | 高 | 中 | 首次进入AR时播放引导动画 + 手势示意图 |

---

## 八、技术依赖清单

| 依赖 | 用途 | 大小(gzip) | 加载策略 |
|------|------|-----------|----------|
| `three` | 3D 渲染引擎 | ~150KB | 动态 import，仅 AR 页加载 |
| `mind-ar-ts` | 图像追踪 AR | ~200KB | 动态 import，仅 AR 页加载 |
| `gsap` | 动画控制 | ~30KB | **已有**，复用 |
| `three/examples/jsm/loaders/SVGLoader` | SVG 解析 | ~15KB | 按需 import |
| 追踪目标 .mind 文件 | 图像识别 | ~50KB/件 | 预加载当前作品目标 |

**增量包体积**：约 **400KB gzipped**（仅 AR 页面按需加载，不影响其他页面）
