# 乐清细纹刻纸 (yqkz) — AR 体验页构建记录

> 构建时间：2026-06-14  
> 文件：`index-ar.html`（单文件，655 行，约 33,451 字节）  
> 位置：`D:\des\PR\to circle\yqkz\index-ar.html`  
> 独立 AR 体验入口页，与 v1-v5 主页面互不影响  
> **本次新增 Three.js 3D 渲染引擎 + 相机 AR 叠加 + GSAP 动画系统。**

---

## 1. 构建动机

v1-v5 的纹样展示均为纯 2D 平面 SVG，无法体现刻纸"镂空透光"的立体美感和多层环绕构图的空间层次。需要一个新的交互维度来呈现刻纸艺术的物理特性：

| 维度 | v1-v5 | AR 页 |
|------|-------|-------|
| **展示维度** | 2D SVG 平面 | 3D 立体 + 相机叠加 |
| **光影效果** | 无 | 四光源 + 阴影投射 |
| **交互方式** | 页面切换 | 自由旋转/缩放/手势 |
| **纹样理解** | 静态观赏 | 层级解构 + 刻制动画 |
| **场景** | 网页浏览 | AR 增强现实体验 |

---

## 2. 技术选型

| 技术 | 版本 | 用途 | 加载方式 |
|------|------|------|----------|
| **Vue 3** | 3.x CDN | 响应式 UI + 状态管理 | `<script>` 标签 |
| **Three.js** | 0.160.0 | 3D 渲染引擎 | ES Module importmap |
| **OrbitControls** | 同 Three.js | 3D 视口交互（旋转/缩放/平移） | ESM import |
| **GSAP** | 3.12 | 入场动画 + 刻制过程 + 过渡效果 | `<script>` CDN |

**关键技术决策**：

1. **ES Module importmap**：Three.js r160 已移除 `examples/js/` 目录，必须使用 ESM 方式加载 `three` 和 `three/addons/`
2. **独立页面**：不修改 v4/v5 主文件，AR 体验作为独立入口，避免引入 Three.js 重依赖
3. **SVG → Canvas → Texture**：复用 v4 的 SVG 数据，渲染到离屏 Canvas 后作为 Three.js 纹理贴图

---

## 3. 纹样数据

复用 v4 的 8 种核心纹样，每种包含两套 SVG：

| 纹样 | 分类 | 构图 | SVG 400×400 (3D 纹理) | SVG 120×120 (侧栏缩略) |
|------|------|------|------------------------|------------------------|
| 牡丹纹 | 花鸟 | 放射式 | 8瓣双层放射 + 双层内瓣 + 6枚子瓣 + 实心花蕊 | 简化 8瓣 + 花蕊 |
| 龙凤呈祥 | 吉祥 | 放射式 | 3层同心圆 + 12枚椭圆花瓣 + 12枚圆点 + 中心 | 2层同心圆 + 中心 |
| 万字连环 | 几何 | 适合纹样 | 双层方框 + 5×5网格万字纹 + 中心圆 + 菱形 | 方框 + 万字 + 圆 |
| 蝴蝶纹 | 花鸟 | 对称式 | 4层翅膀椭圆 + 躯干线 + 4个镂空圆 | 简化 4层翅膀 + 躯干 |
| 双鱼纹 | 花鸟 | 对称式 | 镜像双鱼 + 鱼身细节(眼/鳍/鳞) | 简化镜像双鱼 |
| 莲花纹 | 花鸟 | 放射式 | 12瓣放射 + 双层蕊 + 水波纹 | 简化 12瓣 + 水波 |
| 回纹 | 几何 | 连续纹样 | 4×4网格回纹单元 | 3×3网格简化 |
| 如意纹 | 吉祥 | 对称式 | 双层云头 + 柄部 + 底部弧线 | 缩小版云头 + 柄 |

---

## 4. 功能模块

### 4.1 三种查看模式

| 模式 | 功能 | 实现 |
|------|------|------|
| **3D 展示** | 纹样贴图为 3D 纸板，自由旋转/缩放/平移 | OrbitControls + 自动旋转 |
| **相机 AR** | 调用设备摄像头作为背景，3D 模型叠加于真实环境 | `getUserMedia({facingMode:'environment'})` + 透明渲染器 |
| **层级解构** | 纹样拆分为 3 层环形几何体，沿 Z 轴分离展示 | Three.js RingGeometry + Z 轴位移动画 |

### 4.2 灯光系统

```
环境光 AmbientLight(0xfff5e6, 0.5) — 暖色室内光基底
  +
主光源 DirectionalLight(0xffe8cc, 1.2) — 右上方，投射阴影
  +
背光   DirectionalLight(0xfff0e0, 0.6) — 从纸板背面照射（模拟透光）
  +
轮廓光 PointLight(0xffd4a0, 0.4) — 左侧补光
```

阴影配置：PCFSoftShadowMap，1024×1024 阴影贴图，ACESFilmic 色调映射。

### 4.3 交互动画

| 动画 | 触发方式 | GSAP 参数 |
|------|----------|-----------|
| **纹样切换** | 点击侧栏卡片 | `scale: 0→1` + `rotation.y: -0.3→0`，`back.out(1.4)` |
| **刻制动画** | 点击"刻制动画"按钮 | `scale: 0.8→1` + `rotation.z: -0.1→0` + `opacity: 0→1` |
| **自动旋转** | 默认开启 | OrbitControls `autoRotateSpeed: 1.5`，阻尼 0.08 |
| **相机开关** | 点击"开启相机" | 视频流 opacity `0→1`，过渡 0.5s |

### 4.4 纹样 3D 模型结构

```
paperGroup (THREE.Group)
  ├─ paperMesh (BoxGeometry 3×3×0.04) — SVG 纹理正面
  ├─ backMesh (BoxGeometry 3.02×3.02×0.005) — 米白背面
  ├─ frameMesh (BoxGeometry 3.2×3.2×0.06) — 暖灰边框
  └─ layerMeshes[0..2] (RingGeometry) — 层级解构用环形层
```

### 4.5 侧栏系统

- **分类筛选**：全部 / 花鸟 / 吉祥 / 几何
- **纹样卡片**：SVG 缩略图 + 名称 + 分类/构图标签
- **响应式**：≤900px 时侧栏变底部横向滚动

---

## 5. 文件结构

```
index-ar.html (655 行)
├── <head>
│   ├── importmap (Three.js + addons ESM 映射)
│   ├── Vue 3 CDN + GSAP CDN
│   └── <style> (约 160 行 CSS)
│       ├── Design Tokens (:root 变量)
│       ├── Header / 导航栏
│       ├── 3D 查看器 (.viewer)
│       ├── 相机视频 (.cam-video)
│       ├── 控制按钮 (.vo-btn / .cam-toggle)
│       ├── 信息面板 (.info-badge)
│       ├── 注释气泡 (.annotation)
│       ├── 侧栏 (.sidebar / .sb-item)
│       └── 响应式 (@media ≤900px)
├── <body>
│   ├── Vue 模板 (约 80 行 HTML)
│   └── <script type="module"> (约 340 行 JS)
│       ├── import Three.js + OrbitControls
│       ├── PATTERNS 数据 (8 种纹样 × 2 套 SVG)
│       └── Vue 3 setup()
│           ├── Three.js 场景初始化
│           ├── SVG → Canvas → Texture 转换
│           ├── 3D 模型构建 (buildPattern)
│           ├── 层级解构 (buildLayers)
│           ├── 动画循环 (animate)
│           ├── 刻制动画 (playCarving)
│           ├── 线框切换 (toggleWireframe)
│           ├── 相机控制 (toggleCamera)
│           └── 模式切换 (setMode)
```

---

## 6. CDN 依赖清单

| 依赖 | URL | 大小(gzip) |
|------|-----|-----------|
| Vue 3 | `unpkg.com/vue@3/dist/vue.global.prod.js` | ~45KB |
| GSAP 3.12 | `cdn.jsdelivr.net/npm/gsap@3.12/dist/gsap.min.js` | ~30KB |
| Three.js 0.160 | `unpkg.com/three@0.160.0/build/three.module.js` | ~150KB |
| OrbitControls | `unpkg.com/three@0.160.0/examples/jsm/controls/OrbitControls.js` | ~10KB |
| **合计** | | **~235KB** |

> 注：Three.js + OrbitControls 仅 AR 页面加载，不影响 v4/v5 主页面的首屏性能。

---

## 7. 与 v4 的数据映射

| v4 数据源 | AR 页用途 |
|-----------|----------|
| `works[].svg` (SVG 400×400) | → `PATTERNS[].svg400` → Three.js Canvas 纹理 |
| `patterns[].svg` (SVG 120×120) | → `PATTERNS[].svg120` → 侧栏缩略图 |
| `works[].title / desc / cat` | → `PATTERNS[].name / desc / cat` |
| `patterns[].comp` | → `PATTERNS[].comp` (构图类型) |
| `:root` CSS 变量 (24个) | → AR 页复用同一套 Design Tokens |
| GSAP 动画模式 | → 入场动画 / 刻制动画复用 `fromTo` + Timeline |

---

## 8. 验证结果

| 测试项 | 结果 |
|--------|------|
| 页面加载 (HTTP 200) | ✅ 33,451 字节 |
| Three.js 初始化 | ✅ WebGLRenderer + OrbitControls 正常 |
| 默认纹样渲染 | ✅ 牡丹纹 SVG 纹理贴图正确 |
| 纹样切换 (→龙凤呈祥) | ✅ 信息面板 + 3D 模型同步更新 |
| 自动旋转 | ✅ OrbitControls 阻尼旋转 |
| 加载提示消失 | ✅ setTimeout 300ms 后过渡隐藏 |
| 控制台错误 | ✅ 无 error/warning |
| CDN 资源加载 | ✅ 全部 200 (unpkg 302 重定向正常) |

---

## 9. 已知问题

- **3D 模型为平面纸板**：当前使用 BoxGeometry 贴图，未实现 SVG path 的 ExtrudeGeometry 挤出效果（需要 SVGLoader 解析 + Shape 生成，技术可行但增加代码复杂度）
- **镂空效果有限**：通过纹理贴图模拟，真实的"光线穿过镂空部分"效果需要 CSG 布尔运算或 alphaMap 透明贴图
- **相机 AR 无图像追踪**：当前仅叠加相机视频流 + 3D 模型，未使用 MindAR 进行实体刻纸识别追踪
- **层级解构为简化模型**：使用 RingGeometry 近似，非真实纹样分层数据
- **iOS Safari**：importmap 需要 iOS 16.4+（2023年3月），旧版不支持

---

## 10. 后续优化方向

| 优先级 | 方向 | 预估工作量 |
|--------|------|-----------|
| P1 | SVGLoader + ExtrudeGeometry 真实 3D 挤出 | 中 |
| P1 | AlphaMap 透明贴图实现真实镂空 | 中 |
| P2 | MindAR 图像追踪（扫描实体刻纸触发 3D） | 高 |
| P2 | 纹样文化注释气泡系统 | 低 |
| P3 | 编辑器作品 → AR 3D 化 | 高 |
| P3 | WebXR Hit Test 平面放置模式 | 中 |
