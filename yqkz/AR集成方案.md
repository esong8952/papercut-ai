# 乐清细纹刻纸 · AR 增强体验集成方案

> 基于现有项目（Vue 3 + GSAP + Canvas 2D + SVG）的架构，设计一套可落地的 Web AR 功能方案  
> 调研时间：2026年6月

---

## 一、AR 技术选型

### 1.1 Web AR 技术全景对比

| 技术 | 追踪方式 | iOS Safari | Android Chrome | 开源/免费 | 体积 | 本项目适用度 |
|------|----------|-----------|----------------|-----------|------|-------------|
| **8th Wall** | 图像追踪 + SLAM | ✅ 最佳 | ✅ 最佳 | ✅ 开源(2026·MIT) | ~500KB | ★★★☆☆ |
| **MindAR** | 图像追踪 + 人脸追踪 | ✅ | ✅ | ✅ 开源 | ~800KB | ★★★★★ |
| **AR.js** | 标记追踪 + 图像追踪 | ✅ | ✅ | ✅ 开源 | ~350KB | ★★★★☆ |
| **WebXR Native** | Hit Test + SLAM | ❌ 不支持 | ✅ | ✅ 原生 | 0 | ★★★☆☆ |
| **Zappar** | 图像追踪 + 人脸 | ✅ | ✅ | ❌ 付费 | ~400KB | ★★★☆☆ |

> 注1：8th Wall 已于 2026 年 2 月以 MIT 协议开源，但官方托管平台同期关停（已发布体验运行至 2027-02），生态处于过渡期，故不作首选。  
> 注2：MindAR **仅支持图像追踪与人脸追踪，没有平面检测能力**——平面放置只能依赖 WebXR Hit Test（仅 Android Chrome），详见 §3.2 模式B。

### 1.2 推荐方案：MindAR + Three.js 组合

**选型理由**：

1. **完全免费开源**，无授权费，适合非遗文化公益项目
2. **图像追踪能力强**——用实体刻纸作品作为追踪目标，识别后叠加数字内容（⚠️ 细线条+对称纹样原图特征点不足，追踪目标图必须按 §7 增强特征后使用）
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

当前项目的 SVG 纹样使用 `stroke`（描边）+ `fill="none"` 方式绘制（见 `pattern-renderer.ts` 输出）。

**⚠️ 关键约束：`SVGLoader.createShapes()` 只处理 fill 填充路径，对纯描边 SVG 会得到空结果**。必须使用 `SVGLoader.pointsToStroke()` 将描边转换为带宽度的三角面：

```javascript
// composables/useSvgTo3D.js
import * as THREE from 'three'
import { SVGLoader } from 'three/examples/jsm/loaders/SVGLoader.js'

/**
 * 将项目的 SVG 纹样字符串转换为 Three.js 网格
 * 核心思路：stroke描边 → pointsToStroke（描边三角化）→ 平面网格微层叠
 * 注意：不能用 createShapes()——它只认 fill，项目纹样全部是 fill="none"
 */
export function useSvgTo3D() {

  function svgStringToMesh(svgString, options = {}) {
    const {
      color = '#c73e3a',   // 朱红色
      scale = 0.01,        // SVG坐标 → 世界坐标缩放
      layerGap = 0.02      // 路径间微小 z 偏移，制造层叠刻痕感
    } = options

    const loader = new SVGLoader()
    const data = loader.parse(svgString)  // 直接 parse 字符串，无需 Blob URL
    const group = new THREE.Group()

    data.paths.forEach((path, i) => {
      const style = path.userData.style
      const strokeWidth = style.strokeWidth || 1

      path.subPaths.forEach(subPath => {
        // 描边 → 带宽度的三角面几何体（核心 API）
        const geometry = SVGLoader.pointsToStroke(
          subPath.getPoints(),
          { ...style, strokeWidth: strokeWidth * 1.2 } // 略加粗保证移动端可见
        )
        if (!geometry) return

        // 材质：模拟纸质触感 + 朱红着色
        const material = new THREE.MeshStandardMaterial({
          color: new THREE.Color(color),
          roughness: 0.85,    // 纸张粗糙度
          metalness: 0.0,     // 非金属
          side: THREE.DoubleSide,
          transparent: true   // GSAP opacity 入场动画必需
        })

        const mesh = new THREE.Mesh(geometry, material)
        mesh.position.z = i * layerGap
        group.add(mesh)
      })
    })

    group.scale.set(scale, -scale, scale) // SVG Y轴向下 → 翻转
    return group // 同步返回，无需 Promise
  }

  return { svgStringToMesh }
}
```

> 说明：刻纸本体极薄，平面描边网格 + 微小 z 层叠已足够表现"纸"的质感；P0 精品纹样可升级为 `TubeGeometry` 沿路径生成圆管截面，立体刻痕感更强（代价约 3~5 倍面数，仅限简单纹样）。

### 2.2 镂空效果实现

刻纸的核心是"镂空透光"。在 3D 空间中，需要将 SVG 中的 `fill="none"` 部分实际挖空：

```javascript
// composables/useHollowEffect.js
import * as THREE from 'three'
import { SVGLoader } from 'three/examples/jsm/loaders/SVGLoader.js'

/**
 * 生成真正的镂空效果——不是"画线"，而是"挖洞"
 * 原理：Shape.holes 挖孔（ExtrudeGeometry 原生支持，无需 CSG 库）
 * ⚠️ 约束：只有"闭合"子路径才能作为孔洞，且绕向必须与外轮廓相反；
 *    开放的描边线条无法挖孔——需在纹样数据层为可镂空区域提供闭合轮廓
 */
export function useHollowEffect() {

  function createHollowPapercut(svgString, size = 2) {
    const loader = new SVGLoader()
    const data = loader.parse(svgString)

    // 基础纸板（矩形轮廓，逆时针绕向 = 实体）
    const paperShape = new THREE.Shape()
    paperShape.moveTo(-size, -size)
    paperShape.lineTo(size, -size)
    paperShape.lineTo(size, size)
    paperShape.lineTo(-size, size)
    paperShape.closePath()

    // 闭合子路径 → 孔洞（从纸板中"挖去"）
    data.paths.forEach(path => {
      path.subPaths.forEach(subPath => {
        const pts = subPath.getPoints()
        if (pts.length < 3) return
        // 只接受闭合轮廓：首尾点距离足够近
        if (pts[0].distanceTo(pts[pts.length - 1]) > 0.5) return
        // 修正绕向：孔洞需为顺时针（与外轮廓相反）
        if (!THREE.ShapeUtils.isClockWise(pts)) pts.reverse()
        paperShape.holes.push(new THREE.Path(pts))
      })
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
    return mesh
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
 * 生成"打印用"追踪目标图片（供用户打印后对准）
 * ⚠️ .mind 追踪描述文件无法在运行时生成，必须用官方编译器离线预编译：
 *    https://hiukim.github.io/mind-ar-js-doc/tools/compile
 * ⚠️ 细线条+对称纹样特征点不足，打印图必须叠加不对称边框/题字/朱砂印章
 *    等特征元素，否则编译质量低、追踪漂移（见 §7 风险表）
 */
export async function generateARTarget(svgString) {
  // 1. SVG → Canvas 高分辨率渲染，并叠加特征元素（边框+题字+印章）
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
      
      // 2. 输出为打印用的 PNG
      canvas.toBlob((blob) => {
        resolve({
          targetImage: URL.createObjectURL(blob),
          // 对应的 .mind 文件在构建期批量预编译，运行时直接引用
          mindFile: `/ar/targets/${slug}.mind`
        })
      }, 'image/png')
    }
    img.src = url
  })
}
```

#### 模式B：桌面 AR（仅 Android，增强项）

**触发方式**：用户对准任意平面，纹样"放置"在桌面上

> ⚠️ **MindAR 没有平面检测能力**（仅图像/人脸追踪），平面放置只能走 WebXR Hit Test，
> 而 iOS Safari 不支持 WebXR。因此模式B定位为 **Android Chrome 专属增强项**，
> iOS 用户统一走模式A（图像追踪）或 3D 预览降级，不依赖本模式。

```javascript
// composables/useSurfaceAR.js
/**
 * WebXR Hit Test 平面放置（Android Chrome 81+）
 * 不需要追踪目标图片，纹样直接"放置"在检测到的平面上
 */
export function useSurfaceAR() {

  async function initSurfaceTracking(renderer) {
    // 能力检测：不支持则抛出，由调用方降级到 3D 预览
    const supported = await navigator.xr?.isSessionSupported('immersive-ar')
    if (!supported) throw new Error('WebXR AR not supported')

    const session = await navigator.xr.requestSession('immersive-ar', {
      requiredFeatures: ['hit-test']
    })
    renderer.xr.enabled = true
    renderer.xr.setReferenceSpaceType('local')
    await renderer.xr.setSession(session)

    // Hit Test 源：以屏幕中心射线检测平面
    const viewerSpace = await session.requestReferenceSpace('viewer')
    const hitTestSource = await session.requestHitTestSource({ space: viewerSpace })

    return { session, hitTestSource }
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
| **截图按钮** | 保存 AR 合成照片 | video 帧 + WebGL 画布双层合成（见 §4.3） |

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
Phase 0: 追踪可行性 Spike（成败验证，必须前置）  ← 1周
  ├─ 选2幅纹样（龙凤呈祥/花开富贵）叠加特征边框后打印
  ├─ mind-ar 官方编译器生成 .mind → iOS Safari / Android Chrome 实机追踪测试
  └─ 不达标 → 图像追踪降级为"3D 预览 + Android 平面放置"，Phase 2/3 范围相应缩减

Phase 1: 基础 3D 展示（无 AR，与 Phase 0 并行）   ← 2周
  ├─ Three.js 引入 + SVG 描边 → 3D 转换器（pointsToStroke 管线）
  ├─ 3D 纹样预览组件（画廊详情页内嵌）
  └─ 基础灯光 + 材质

Phase 2: 静态 AR 叠加（依赖 Phase 0 通过）       ← 2周  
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

按项目实际架构（**Vite + Vue 3 + Vue Router**，非 Nuxt）组织：

```
yqkz-next/
├── src/
│   ├── components/
│   │   └── ar/                      # ← 新增 AR 目录
│   │       ├── ARViewer.vue         # AR 查看器主组件
│   │       ├── ARButton.vue         # AR 入口按钮
│   │       ├── Pattern3D.vue        # 3D 纹样预览（无相机降级共用）
│   │       ├── AnnotationBubble.vue # 文化注释气泡
│   │       └── ARScreenshot.vue     # AR 截图/分享
│   ├── composables/
│   │   ├── useSvgTo3D.ts           # SVG 描边 → Three.js 转换
│   │   ├── useHollowEffect.ts      # 镂空效果
│   │   ├── usePapercutScene.ts     # 场景灯光
│   │   ├── usePapercutAnimation.ts # GSAP 动画序列
│   │   ├── useARGestures.ts        # 手势交互
│   │   └── useSurfaceAR.ts         # WebXR 平面放置（仅 Android）
│   ├── core/
│   │   └── ar-loader.ts            # three / mind-ar 动态 import 封装
│   ├── views/
│   │   └── ARView.vue              # AR 体验独立页（路由懒加载）
│   └── router/index.ts             # 新增 /ar/:slug 懒加载路由
└── public/
    └── ar/
        ├── targets/                 # 预编译的 .mind 追踪文件
        │   ├── dragon-phoenix.mind
        │   ├── fish-lotus.mind
        │   └── ...
        └── textures/                # 纸质材质贴图
            ├── rice-paper.jpg
            └── paper-grain.jpg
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
import { useSvgTo3D } from '@/composables/useSvgTo3D'
import { usePapercutScene } from '@/composables/usePapercutScene'
import { usePapercutAnimation } from '@/composables/usePapercutAnimation'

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
  // ⚠️ WebGL 画布是透明图层，直接 toDataURL 截不到相机画面，
  //    必须把 video 帧与 WebGL 画布合成到离屏 canvas
  //    （且需在 render 后同帧读取，或开启 preserveDrawingBuffer）
  const { renderer } = mindar
  const video = container.value.querySelector('video') // MindAR 注入的相机流
  const out = document.createElement('canvas')
  out.width = renderer.domElement.width
  out.height = renderer.domElement.height
  const ctx = out.getContext('2d')

  // 先铺相机帧（按 cover 方式铺满），再叠加 3D 图层
  ctx.drawImage(video, 0, 0, out.width, out.height)
  renderer.render(mindar.scene, mindar.camera) // 同帧重渲染后立即读取
  ctx.drawImage(renderer.domElement, 0, 0)

  const a = document.createElement('a')
  a.download = `刻纸AR_${props.artwork.title}_${Date.now()}.png`
  a.href = out.toDataURL('image/png')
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

在 `yqkz-next` 现有的 `src/views/GalleryView.vue` 作品信息面板中添加 AR 入口：

```javascript
// 在 GalleryView.vue 的作品信息面板中追加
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
  // MindAR ~200KB gzipped（官方包 mind-ar，带 three 集成版入口）
  await import('mind-ar/dist/mindar-image-three.prod.js')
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
| **仅支持 WebXR**（Android Chrome） | 平面放置模式：纹样放在检测到的桌面上 |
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

优先级同时考虑 **3D 展示价值** 和 **图像追踪友好度**（重复/对称纹样特征歧义大，追踪易漂移）：

| 优先级 | 纹样 | 3D 展示价值 | 追踪友好度 | 说明 |
|--------|------|-------------|------------|------|
| **P0** | 龙凤呈祥 | 同心圆+放射结构，旋转展示极佳 | 中（需加特征边框） | 首选 Spike 验证对象 |
| **P0** | 花开富贵 | 多层花瓣逐层展开契合度高 | 中（非周期性结构） | 随 Spike 同步验证 |
| **P1** | 百蝶穿花 | 多只蝴蝶可分离做飞散动画 | 中 | 蝶群分布不规则，特征尚可 |
| **P1** | 鱼戏莲叶 | 多色纹样，材质着色丰富 | 中 | 多色块面反而提升特征量 |
| **P2** | 梅兰竹菊 | 四象限布局，各区域独立展示 | 低（四区对称） | 优先用于 3D 预览模式 |
| **P2** | 万字连环 | 纯几何，层级解构动画效果明显 | **差**（高度重复，追踪必漂移） | **不做图像追踪**，仅用于 3D 预览/桌面放置 |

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
| **细线条+对称纹样特征点不足，无法稳定追踪** | 高 | 极高 | Phase 0 实机 Spike 前置验证；打印目标叠加不对称边框/题字/朱砂印章；仍失败则砍掉图像追踪，保留 3D 预览 + Android 平面放置 |
| **iOS Safari 图像追踪不稳定** | 高 | 高 | MindAR 已优化 iOS；准备 3D 预览降级 |
| **复杂纹样帧率过低** | 中 | 高 | LOD 分级 + 低模替代 + 纹理贴图降级 |
| **相机权限被拒** | 中 | 中 | 提供"模拟 AR"模式（CSS 3D 旋转展示） |
| **追踪目标需离线编译** | 确定发生 | 低 | 官方编译器批量编译 .mind，构建时自动化（工作流问题，非风险） |
| **用户不理解AR操作** | 高 | 中 | 首次进入AR时播放引导动画 + 手势示意图 |

---

## 八、技术依赖清单

| 依赖 | 用途 | 大小(gzip) | 加载策略 |
|------|------|-----------|----------|
| `three` | 3D 渲染引擎 | ~150KB | 动态 import，仅 AR 页加载 |
| `mind-ar` | 图像追踪 AR（官方包；mind-ar-ts 为社区移植，维护不稳定，不选） | ~200KB | 动态 import，仅 AR 页加载 |
| `gsap` | 动画控制 | ~30KB | **已有**，复用 |
| `three/examples/jsm/loaders/SVGLoader` | SVG 解析 + pointsToStroke | ~15KB | 按需 import |
| 追踪目标 .mind 文件 | 图像识别 | ~50KB/件 | 预加载当前作品目标 |

**增量包体积**：约 **400KB gzipped**（仅 AR 页面按需加载，不影响其他页面）

**部署前提**：相机调用（getUserMedia）必须 **HTTPS** 环境（localhost 除外），真机联调需用 `vite --host` + 自签证书或内网穿透。
