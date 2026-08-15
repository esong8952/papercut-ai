# 乐清细纹刻纸 · 纹样语法实验室 —— 项目架构档案

> 本文档是给后续改造/维护 Agent 的**完整交接档案**。基于对代码的逐文件通读整理，先读本文再动手。
> 最后核对时间：2026-08（工作区含未提交变更，见文末「改造者必读」）。
>
> **整合来源说明**：本文档整合了此前会话的分析成果——① zcode 会话 `sess_e62068c7`（2026-08-15，deepseek-v4-flash，导出存档 `D:\des\to circle - 看看这个的架构.json`，日志 `C:\Users\EDY\.zcode\cli\log\zcode-2026-08-15.jsonl`）的 4 轮架构分析（总体/核心层/组件机制/工程决策）与后续"摸透"探索；② 本档案作者对全工程的逐文件通读 + git 状态核实 + 部署链路核对。两路结论一致，本文档为合并定稿版。

---

## 0. 一句话定位

**国家级大创项目「AI 语义操作视角下乐清细纹刻纸数字化保护与活化设计」的前端主站。**
核心思想：把非遗传承人口传的构图规矩显式化为**可计算的语法规则引擎**，用规则引擎驱动纹样生成与评判；网站每一次交互（选纹样/换组合）都自动沉淀一条**带语法标注的训练样本**（面向 kohya_ss LoRA 训练）——即"网站即数据采集器"。AI 推理阶段三接入 ComfyUI，当前全站由规则引擎 mock 驱动。

---

## 1. 工作区目录地图（`D:\des\PR\to circle`）

```
to circle/
├── yqkz/yqkz-next/          ★ 核心前端工程（Vue 3 + Vite 8 + TS）—— 绝大多数改造发生地
│   ├── src/                 见 §3-§6
│   ├── dist/                构建产物（gitignore，由 make_deploy.py 使用）
│   ├── README.md            项目自述（页面结构、技术栈、演示快捷键）
│   ├── DESIGN_SYSTEM.md     设计规范（色彩铁律、品牌符号、动效）★ 改 UI 前必读
│   ├── CHANGELOG.md         功能变更史（含踩坑记录，改前先翻）
│   ├── vite.config.ts       构建配置
│   ├── uno.config.ts        UnoCSS 配置（token 映射）
│   └── .npmrc               ignore-scripts=true（mind-ar 依赖链 postinstall 的坑）
├── yqkz/                    主站周边
│   ├── make_deploy.py       打发布包 deploy.zip（字体子集化裁剪）★ 部署链路核心
│   ├── deploy_vercel.ps1    Vercel 一键部署脚本（钉死 circle 项目链接）
│   ├── deploy/              Vercel 部署目录（每次解包重建，含 .vercel 链接）
│   ├── deploy.zip           最新发布包
│   ├── .env.local           Vercel OIDC 令牌（*.local 已被 gitignore，勿提交/勿外传）
│   ├── index*.html          早期单文件版本（v2-v5 历史，已废弃）
│   ├── AR集成方案.md / 构建记录*.md / 全新技术方案与实现策略.md 等  方案与决策记录
│   └── yqkz-next-备份-20260729/  旧备份（勿动）
├── 故事页/                  独立 HTML 叙事页（/story/，gsap 本地 lib，不属 Vue 工程）
├── ai/                      Python 生图脚本（generate_image.py 等，独立于前端）
├── deploy/  deploy1/        旧版静态产物（历史，勿混淆）
├── deploy.zip               旧发布包（历史）
├── ArView.vue               根目录空文件（残留，未使用）
├── 启动网站.bat             本地预览启动脚本（自动装依赖/开 5173/--host 开放局域网）
├── 纹样语法实验室-概念原型.html  早期独立 HTML 原型（54KB，2026-05）
├── 李珈源-"国创项目"申报表.doc    项目申报文档
├── 会话记录-20260815-架构分析.md  本档案配套的架构分析会话记录（77KB，未跟踪）
├── 项目解析.md 等 .md       项目策划/评审向文档
└── .gitignore               根：忽略密钥 `ai/新建 文本文档 (4).txt` 与 `*.local`；`yqkz/.gitignore` 仅忽略 `.vercel`、`.env*`（密钥严禁入库）
```

---

## 2. 技术栈

| 层 | 选型 | 备注 |
|---|---|---|
| 构建 | Vite 8 + TypeScript strict + `vue-tsc -b` | `npm run build` 先类型检查 |
| 框架 | Vue 3.5（Composition API + `<script setup>`） | |
| 路由 | Vue Router 4 **hash 模式**，全部 lazy 路由 | 部署到子路径/静态托管安全 |
| 状态 | Pinia 3 | 4 个 store：app / lab / editor / gallery |
| 动效 | GSAP 3.12（含 ScrollTrigger） | |
| 3D/AR | three 0.185 + mind-ar 1.2.5（走官方预打包 `dist/mindar-image.prod.js`） | 全部动态 import |
| 画布 | fabric 6（**仅死代码 EditorView 用**）；转绘线稿是原生 canvas | |
| 样式 | UnoCSS + CSS 自定义属性 Design Token（`styles/tokens.css`） | 视觉规范见 DESIGN_SYSTEM.md |
| 持久化 | idb-keyval（IndexedDB） | lab 样本集 / AR 追踪目标缓存 |
| i18n | vue-i18n（zh-CN / en / ja） | locales 在 `src/locales/` |
| 字体 | @fontsource 自托管（可变字体 Noto Serif SC / Cormorant Garamond + IBM Plex Mono） | **离线可用**，断网不掉字体 |
| 音频 | Web Audio 程序化合成（`core/carve-sound.ts`） | 零音频素材 |
| 质量 | 无测试框架：全仓库无 test/spec 文件、无 vitest/jest 配置，package.json 无 test 脚本 | 唯一质量防线：`npm run build`（vue-tsc -b 类型检查 + vite build） |

---

## 3. 路由与页面（`src/router/index.ts`）

| 路由 | 组件 | 职责 | bare? |
|---|---|---|---|
| `/` | LabView | **核心**：纹样语法实验室 | |
| `/repaint` | RepaintView | AI 转绘（线稿 → 规则引擎基线出图） | |
| `/compare` | CompareView | 成果对比（拉杆/评语对/数据看板） | |
| `/about` | AboutView | 项目简介 + 四阶段路线 + 一页纸摘要下载 | |
| `/hand` | HandView | 掌上观纹：扫码落地裸页（`meta.bare`） | ✔ 不挂全站壳 |
| `/ar` | ArView | 实景观纹：明信片扫码 AR 落地页（bare） | ✔ |
| 兜底 | | 重定向 `/` | |

- bare 路由在 `App.vue` 用 `route.meta.bare` 控制不渲染 AppHeader/BreadcrumbNav。
- `/hand` 与 `/ar` 都从 **URL query**（`f`/`m`/`c`）读纹样组合，经 `stateFromQuery()` 白名单校验，非法值回落默认组合——**两处共用同一口径**，改动注意保持同步。
- Header 里还有 `/story/` 导航：故事页是**独立 HTML 目录**（Vercel 静态部署 `story/` 子目录），不是 Vue 路由，`AppHeader.go()` 用 `location.href` 直跳。

---

## 4. 核心数据流（全站主线）

```
LabState { frame, mid, core }   ← 三个纹样 unitId（如 juchi/yueya/tianzi）
        │
        ├─ renderPattern()     → RenderResult{ paths: PathSpec[], cuts 刀数, symmetry 对称重数, size, center, clipRadius }
        ├─ evaluateGrammar()   → Verdict[]（classic 传统 / rare 少见 / avoid 忌用，来源 global|slot|pair）
        └─ buildAnnotation()   → GrammarAnnotation（JSON 标注，含 kohya_ss 训练 caption）
              │
              ▼
   Pinia lab store（computed 缓存 render/verdicts）
              │
              ├─ 组件消费：PatternPreview(SVG 渲染+量测+动画) / GrammarPanel(评语卡) / StatsBar(统计) / UnitLibrary(选纹样)
              └─ recordSample()：每次换纹样 → 标注写入 history → IndexedDB（上限 200 条）→ SampleDrawer 可筛选/导出 JSONL
```

**关键设计：`assignUnit()`/`randomClassic()` 每次都会 `recordSample()`**——换一个纹样就沉淀一条训练样本（id 形如 `GRAMMAR-0001`，编号只增不减保证唯一）。网站既是展示工具也是训练数据采集工具。

派生链上全部是**纯函数**（`src/core/`），与 Vue/DOM 解耦：
- `pattern-data.ts` → 单元数据 + 几何工具
- `pattern-renderer.ts` → LabState → SVG 路径数组
- `grammar-rules.ts` + `grammar-rules.data.ts` → LabState → 评语
- `grammar-export.ts` → 标注 schema + 下载工具
- `share-card.ts` / `postcard.ts` / `summary-sheet.ts` → Canvas 直绘的 PNG 导出物

---

## 5. 分层详解

### 5.1 `src/core/`（纯函数核心，零 UI 依赖）★ 项目灵魂

| 文件 | 行数 | 职责与要点 |
|---|---|---|
| `pattern-data.ts` | 131 | 10 种纹样单元（`UNITS`），三类：`band` 骨架（正字/锯齿/人字/工字/月牙/波浪）、`field` 底纹（田字/龟背/鱼鳞）、`motif` 主体（菊花）；`MOTIFS` 是局部坐标的几何段（`d` 路径 / `poly` 多边形 / `petal` 花瓣）；`CLASSICS` 8 组传承人认可的经典组合（mock 生图随机池）；`stateFromQuery()` URL 参数校验；`SLOT_NAMES` 外框/中圈/主体 |
| `pattern-renderer.ts` | 268 | **渲染器**：`renderPattern()` 生成三圈层 SVG 路径。路径带 `layer`（刻线动画分组）与 `clipped`（底纹裁剪）标记；**刀数是逐路径累加的真实估算**；对称重数 `gcd(外圈重复数, 中圈重复数, 花瓣数)`。`toSvgString()` 序列化独立 SVG（导出/mock/AR/分享卡四方复用）。画布 480×480，外圈 468px，底纹裁剪半径 146 |
| `grammar-rules.ts` | 71 | **评判引擎**：匹配优先级 `unit 精确 > kind 类型 > 兜底`；整体规则（三圈同纹=忌）→ 圈层规则 → 搭配规则；评语上限 6 条。`source` 字段用于规则溯源气泡 |
| `grammar-rules.data.ts` | 63 | **规则表（纯数据）**：SLOT_RULES / PAIR_RULES / GLOBAL_RULES。占位符 `{unit}`/`{slot}`。**传承人访谈后只改这个文件**——"录入规则就是填表" |
| `grammar-export.ts` | 93 | 标注 schema（`GrammarAnnotation`）+ `buildAnnotation()`（生成 kohya caption：`yueqing_xwkz, frame:juchi, sym:8axis, grammar:valid`）+ 下载工具 |
| `share-card.ts` | 203 | 分享卡 PNG（1080×1350@2x，4:5 竖版）：Canvas 直绘，SVG 栅格化（5s 超时）、评语分级配色、二维码。**画布用色硬编码**（读不到 CSS 变量），改色需同步 |
| `postcard.ts` | 445 | **明信片工坊**：148×100mm@300dpi=1748×1181。正面即 AR 追踪目标图——**内部自行 renderPattern，不接受外部渲染结果**，保证与实物逐像素同源；构图**故意不对称**（题字左/纹样右/三处强特征错位）防位姿漂移。`postcardArUrl()` 按当前站点推导二维码地址 |
| `summary-sheet.ts` | 298 | 一页纸项目摘要（A4 150dpi @2x 可打印）：答辩留档物，文案与申报书口径一致 |
| `carve-sound.ts` | 166 | **刻刀声引擎**：Web Audio 合成（带通噪声脉冲"嗒" + 低通噪声底衬"沙沙"），零音频素材；`AudioContext` 必须在用户手势内创建（浏览器策略）；全站单例，默认静音，偏好存 localStorage |
| `ar-track.ts` | 64 | **AR 追踪目标现场编译**：`compileTrackTarget()` 用 mind-ar `Compiler` 编译明信片图 → 特征 buffer，FNV-1a 图像指纹 + 版本前缀 `yqkz-artrack-v2:` 缓存进 IndexedDB，隐私模式降级每次现编 |
| `ar-loader.ts` | 29 | three / SVGLoader / OrbitControls / BufferGeometryUtils 的**模块级缓存动态 import**（首屏零 3D 增量） |
| `ar-camera.ts` | 192 | 摄像头会话（纯 DOM）：`cameraBlocker()` 预检（安全上下文/媒体设备）；`startCamera()` 后置优先 1280×720；错误分类（denied/notfound/busy…）带中文提示；`composeSnapshot()` 实景+纹样合成 PNG（cover 映射 + 落款压条 + 四角朱砂十字） |
| `project-links.ts` | 7 | `PROJECT_URL` 单一来源（分享卡/关于页链接/明信片二维码共用） |

### 5.2 `src/stores/`（Pinia）

| Store | 职责 | 要点 |
|---|---|---|
| `lab` | 实验室核心状态 | `state`(LabState)/`activeSlot`/`sampleCount`/`history`/`measuredLenCm`/`drawerOpen`/`verdictGen`；computed 缓存 `render`/`verdicts`；`hydrate()` 读 IndexedDB 且**容错降级**（反序列化失败清库重启，异常不冒泡）；`recordSample()` 采样；`TRAIN_TARGET=100` |
| `app` | 全局偏好 | theme(light/dark/auto)/locale/textScale/`demoMode`；demoMode 不写 localStorage（退出即还原） |
| `editor` | 画布编辑器（**仅死代码 EditorView 用**） | 工具/颜色/对称模式/笔刷预设 |
| `gallery` | 作品画廊（**仅死代码 GalleryView 用**） | 动态 import gallery-works.json |

### 5.3 `src/components/`（按功能域组织）

```
components/
├── lab/        实验室三件套 + 附属
│   ├── UnitLibrary.vue      纹样单元库：点选 → lab.assignUnit()（自动推进圈层）
│   ├── PatternPreview.vue   ★388 行 核心预览（见 §6.1）
│   ├── StatsBar.vue         四格统计（刀数/刀程/对称/最细线宽，数字滚动）
│   ├── GrammarPanel.vue     ★243 行 评语卡（见 §6.2）
│   ├── SampleDrawer.vue     样本集抽屉（见 §6.3）
│   └── PostcardDialog.vue   明信片工坊弹层（懒加载）
├── repaint/    转绘页四件套
│   ├── SketchInput.vue      原生 canvas 线稿板（pencil/line/eraser + 对称辅助线 + 撤销栈25步）
│   ├── ParamSliders.vue     三参数滑块（语法约束/线条密度/对称重数）
│   ├── GenerationStage.vue  生成过场动画（ComfyUI 节点流水线式，纯表演层）
│   └── ResultViewer.vue     结果视图（语法标注条 + 判定落章 + 揭示动画）
├── compare/    对比页四件套
│   ├── BeforeAfterSlider.vue  clip-path 拉杆对比（rAF 节流 + 键盘←→微调）
│   ├── MagnifierLens.vue      SVG 放大镜（transform-origin 跟随）
│   ├── DataDashboard.vue      三卡数字滚动 + FID/SSIM 折线 + 传承人评分雷达
│   └── VerdictPairCard.vue    合规×违规并排卡（进视口落章 + 朱砂笔顺圈注）
├── ar/         AR 三件套
│   ├── Pattern3D.vue        ★3D 渲染器（立体预览/AR 叠加共用，见 §6.4）
│   └── ArAnchor.vue          mind-ar 图像追踪锚定组件（懒加载）
├── layout/     AppHeader（含 /story/ 直跳、中/EN/日切换、主题循环）/ BreadcrumbNav / TextureOverlay
├── shared/     SealStamp（朱砂印章三拍节奏）/ GuideSteps（三步法引导）/ DesktopHint（移动端提示层）/
│               ProjectFooter（国创落款）/ SkeletonLoader / ToastNotification / SvgIcon
├── home/ gallery/ editor/   【死代码域】HomeHero/ParticleSystem、StrokeReveal、EditorCanvas/EditorToolbar
└── HelloWorld.vue           Vite 模板残留，未引用
```

### 5.4 `src/composables/`

- `useSvgTo3D.ts`：SVG 描边 → Three.js 3D。**关键坑**：项目纹样全是 `fill="none"` 描边路径，`SVGLoader.createShapes()` 只认 fill 会得到空结果，必须走 `SVGLoader.pointsToStroke()` 三角化描边。剥掉 `<clipPath>`、路径间 z 层叠（layerGap）、`mergeGeometries` 合并单 mesh（一次 draw call）、Y 轴翻转居中。
- `usePapercutScene.ts`：三光源布光（环境 + 侧上暖主光 + **背面透射光**模拟刻纸透光），返回背光句柄。
- `useCanvasEditor.ts`：fabric 编辑器（死代码域，勿复用）。
- `useInView.ts`：进视口一次性触发（数字滚动/落章/描边共用）。

### 5.5 `src/views/` 状态盘点

**接入路由（活）**：Lab / Repaint / Compare / About / Hand / Ar。
**未接入路由（死代码）**：`HomeView`（7 行 stub）、`EditorView`、`GalleryView`、`PatternsView`、`EducationView`——与 `stores/editor`、`stores/gallery`、`components/home|gallery|editor`、`data/gallery-works.json`、locales 的 home/gallery/editor/education/patterns 键、`types/edu.d.ts` 同属旧版残留。**改前先确认目标是否死代码，别在死代码上投入**。这些残留被 `tsconfig.app.json` 的 `exclude` 显式排除（上述 5 个视图 + `components/editor|gallery|home` + `composables/useCanvasEditor.ts` + `stores/editor|gallery`），不参与类型检查，删除不会影响构建；清理前先跟用户确认。

### 5.6 数据/类型/样式/国际化

- `src/data/compare-data.json`：对比页数据源（sliderPairs 3 条 / verdictPairs 3 条 / dashboard 4 期，全部 `mock: true` 占位）。
- `src/data/gallery-works.json`：7 件作品（死代码域 GalleryView 用）。
- `src/types/`：pattern / work / editor / edu / mind-ar（mind-ar 最小类型声明，注释里记录了为什么走 dist 预打包：源码 `?worker&inline` 会让 Vite 预打包报 UNLOADABLE_DEPENDENCY；`MindARThree` 引用了 three r152 已移除的 `sRGBEncoding`，故绕开）。
- `src/styles/tokens.css`：**全站视觉唯一事实来源**（Design Token + 暗色主题 + 大字模式）。`base.css`：reset + 纸纹背景 + focus 规范。
- `src/locales/`：zh-CN / en / ja，键含 nav/home/gallery/editor/education/patterns/about（含死代码域键）。

---

## 6. 关键机制详解

### 6.1 PatternPreview —— "预览即现场"

- **量测**：`measure()` 遍历 DOM `<path>` 用 `getTotalLength()` 求总刀程，按 `30cm/468px` 换算厘米写回 store（**依赖真实 DOM**，StatsBar 首帧可能闪 0）。
- **刻制开场动画**：GSAP timeline 按 `data-layer` 串行（外框→中圈→主体），组内 `stagger` 错峰，与 `carve-sound` 走 `AudioContext` 时钟对齐；`sessionStorage` 记 `yqkz-opening-played` 一次；`Ctrl+Shift+R` 清标记重播。
- **违例圈注**：`avoid` 评语涉及圈层用朱砂虚线圆**按笔顺画出**（`pathLength=100` + dashoffset 100→0）+ 呼吸闪烁 + "忌"章（`verdictGen` 代数递增驱动重放）。
- **扫码带走**：`#/hand?f=&m=&c=` 生成 QR（2x 绘制），`isLocalhost` 检测弹局域网提示。⚠ **地址由 `location.origin+pathname` 拼，没走 `PROJECT_URL`**——与 share-card/postcard 口径不一致，子路径部署时可能出错。
- **透光模式**：暖黑底 + 暖白发光描边（`drop-shadow`），立体预览/AR 共用同一观感。
- 减动效：全站 `prefers-reduced-motion` 尊重（直接呈现终态）。

### 6.2 GrammarPanel —— 评语即"审判"

- 打字机评语（rAF 逐帧，落章后逐字浮现 + 光标 + 落款），`verdictGen` 驱动重放。
- 规则溯源气泡（Figma 评论模式）：等级 + `source` 来源 + 评语原文 + "传承人口述 · 规则表 v0.2"。
- 三级视觉：classic 墨框朱砂勾 / rare 靛蓝虚线 / avoid 朱砂实线+微倾斜+落章震动。
- 导出 SVG / 语法 JSON / 分享卡（防重复点击 + 失败提示）。

### 6.3 SampleDrawer —— 样本集就是数据集管理台

- **只渲染一份预览**（点击行才 renderPattern），不做全列表缩略图（性能取舍）。
- VALID/VIOLATION 筛选；`TRAIN_TARGET=100` 进度条。
- 导出 **JSONL**（每行一条标注，kohya 数据管线直接可用），支持勾选导出。

### 6.4 Pattern3D —— 立体预览 / AR 叠加共用渲染器

- three 全链路懒加载；卸载时完整释放 renderer/geometry/material。
- `overlay` 模式：透明底 + `preserveDrawingBuffer`（供 AR 页读像素合成截图）；非 overlay 有 OrbitControls 自动旋转（用户上手即停）。
- 换纹样/换透光 → `rebuild()` 重建网格与灯光。
- 纹样世界尺寸约 4.7（468px × 0.01），fov 40 在 z≈6.2 处满幅。

### 6.5 ArView —— 双档 AR + 全链路降级

- **悬浮档（float）**：纹样悬在实景上随手机转动（零门槛绝不失败）；**锚定档（anchor）**：mind-ar 图像追踪把纹样钉在明信片上。
- **降级铁律**：任一环节不可用（无摄像头/非安全上下文/权限拒绝/锚定编译失败）→ 退回纯 3D 或悬浮档，**答辩现场不允许白屏**。
- 目标图 `buildPostcard(..., { width: 760 })` 小图编译提速，构建一次复用；换组合即作废旧目标。
- **留影**：`composeSnapshot()` 实景+纹样合成 PNG 下载。
- 摄像头必须用户手势触发（移动端自动播放策略）。

### 6.6 AI 转绘双轨（`src/api/comfyui.ts`）

- 未配置 `VITE_COMFY_URL` → **mock 模式**：随机取 `CLASSICS` 渲染真实 SVG，模拟推理耗时 `1200 + grammarStrength*8` ms。
- `mockPreview()` **Desmos 式即时切档**：拖滑块不重新排队，用 `seed + 参数哈希` 取模在结果池内确定性切换（结果稳定可复现）。
- 配置后走真实 ComfyUI HTTP（`POST /repaint`），**接口契约不变——阶段三接真实模型前端零改动**。
- `RepaintView` 生成请求与过场动画并行（过场即节奏），失败统一在 `onStageDone` 处理避免 unhandled rejection。
- 演示模式进页自动预填 mock 成果（seed=20260729），无空状态。

### 6.7 明信片 = AR 追踪目标（`postcard.ts`）

正面图**内部自行 renderPattern**（不接受外部渲染结果），保证实物与 AR 页逐像素同源；构图故意不对称（题字竖栏左、纹样右、印章/二维码/刀距标尺三处强特征错位）防 mind-ar 位姿漂移。`postcardArUrl()` 按当前站点推导二维码目标。

### 6.8 演示模式（答辩场景一等公民）

`?demo` 或 `Ctrl+Shift+D` 开关（app store）：大字号（`--text-scale`）、转绘页预填、Header 朱砂呼吸圆点、`?` 唤出快捷键面板、`Ctrl+Shift+R` 回演示起点重播开场。快捷键全局监听在 `App.vue`。

---

## 7. 设计规范（改 UI 前必读，摘自上文 DESIGN_SYSTEM.md）

- **色彩铁律**：靛蓝 `--accent #2B5C8F` **只**用于数据/标注层（语法标签、统计数字、图表、流水线状态、参数联动提示）；朱砂 `--red #C23720` **只**用于判定层（印章、违例圈注、忌用标记、演示指示灯、品牌十字）。两色不得混用；同一元素既是数据又是判定时以判定语义优先（朱砂）。朱砂覆盖率 ≤5%。
- **禁止**：3D 粒子、毛玻璃、大圆角卡片、通用 spinner/进度条（等待动画用"刻刀走线"）。
- **品牌符号**：装裱边框+四角朱砂十字；刻刀走线等待动画；朱砂印章（悬停→spring 盖下→淡晕）。
- **动效**：`--ease-out: cubic-bezier(0.16,1,0.3,1)`；`--ease-spring: cubic-bezier(0.34,1.56,0.64,1)`（仅落章/弹出）；笔顺绘制 `pathLength=100` + dashoffset；数字滚动 rAF + easeOutCubic 1.1s；动画重放靠 `verdictGen` + `:key`。
- **字体**：全部自托管，断网不掉字体；中文标题大 letter-spacing（6-10px）。
- **可访问性**：WCAG 2.1 AA；装饰 SVG 一律 `aria-hidden`；动态区 `role="status"`；`:focus-visible`；三级文字缩放。
- **唯一事实来源**：`src/styles/tokens.css`，与 DESIGN_SYSTEM.md 冲突时以 tokens.css 为准。

---

## 8. 性能策略（散布各层，改造时勿破坏）

| 策略 | 实现位置 |
|---|---|
| 3D/AR 零首屏增量 | `core/ar-loader.ts` 动态 import + 模块级缓存 |
| 大组件不进主包 | `Pattern3D`、`PostcardDialog`、`ArAnchor` 用 `defineAsyncComponent` |
| mind-ar 不预打包 | `vite.config.ts` `optimizeDeps.exclude: ['mind-ar']`（其源码用 `?worker&inline`） |
| 3D 单 draw call | `useSvgTo3D` mergeGeometries 合并单 mesh |
| 样本集单预览 | SampleDrawer 只渲染选中项 |
| 字体分片按需 | @fontsource 可变字体 unicode-range 分片 |
| rAF 节流 | BeforeAfterSlider 拖动、数字滚动 |

---

## 9. 部署链路（Vercel）

```
npm run build            # 在 yqkz/yqkz-next 内 → dist/
python make_deploy.py    # 打 deploy.zip：按全站文案字符集裁掉永远用不到的字体分片
                         #   （cyrillic/vietnamese），再逐个就地子集化（subset_font.py，
                         #   文件名不变 CSS 零改动）；缺字 font-display:swap 回退系统衬线
powershell deploy_vercel.ps1  # 解包到 yqkz/deploy/，保住/重建 .vercel 链接（钉死 circle 项目），
                              #   删 .env.local，vercel deploy --prod
```

- Vercel 项目：**circle14/circle**（曾因链接丢失误连到青山湖的 circle14/deploy，脚本专门钉死链接）。
- 另有**千问办公（QwenWork Pages）**分发通道：`make_deploy.py` 生成的 `deploy.zip` 直接拖进千问办公对话框即发布（脚本末行注释），与 Vercel 双通道并存。
- `.env.local` 是 Vercel CLI 生成的 OIDC 令牌，已被 gitignore，**不得提交、不得外传**。
- `/story/` 故事页随发布包放在站点根（`故事页/` 目录原样进包）。
- 本地预览用根目录 `启动网站.bat`（`npx vite --port 5173 --strictPort --host`，开放局域网供评委手机扫码）。
- 演示（扫码 AR/掌上观纹）需要 https 或 localhost——局域网 http 会触发 `cameraBlocker()` 的 `insecure` 降级。

---

## 10. 已知问题 / 坑（改造前先看）

1. **手写 `handUrl` 不走 `PROJECT_URL`**：`PatternPreview.vue` 用 `location.origin+pathname` 拼二维码地址，与 `core/project-links.ts` 口径不一致，Vercel 子路径/预览分支部署时可能出错。改造建议：统一走 `PROJECT_URL`（参考 `postcardArUrl()` 的推导方式）。
2. **死代码面大**：EditorView/GalleryView/PatternsView/EducationView/HomeView + editor/gallery store + home|gallery|editor 组件域 + gallery-works.json + locales 死键，均为旧版残留。改前确认目标是否活代码。
3. **`measure()` 依赖 DOM**：PatternPreview 未挂载时 `measuredLenCm` 无值，StatsBar 首帧可能闪 0。
4. **`GrammarPanel` 打字机与 `verdicts.slice(0,6)` 截断解耦**：极端 >6 条评语时 typing 数组按全量 map，可能显示异常（当前规则数达不到，低风险）。
5. **compare-data.json 是 mock 占位**：FID/SSIM/评分为展示用假数据，答辩前必须换阶段四真实评测；`mock: true` 字段是显式标记。
6. **Canvas 直绘模块用色硬编码**：share-card/postcard/summary-sheet/ar-camera 的 `COLOR` 常量与 tokens.css 亮色主题值一一对应（注释已说明），改主题色必须四处同步。
7. **mind-ar 只能走 dist 预打包**：别改成 `import from 'mind-ar'` 源码（`?worker&inline` 报 UNLOADABLE_DEPENDENCY；CJS 依赖 `long` 浏览器报 `module is not defined`；`MindARThree` 引用已移除的 `sRGBEncoding`）。类型声明在 `types/mind-ar.d.ts`。
8. **`ignore-scripts=true`（.npmrc）**：新依赖若依赖 postinstall 原生产物需评估；本地与 Vercel 行为须一致。
9. **`useCanvasEditor.ts` 的 `setTemplate()` 有 TDZ bug**（约 L173-179：在 `let fCanvas` 声明之前就引用它）——已被 tsconfig 排除类型检查、且 `EditorView` 未接入路由，故从未在运行时触发。**只在这两个前提都改变时才需要修**（例如将来要把 fabric 编辑器复活为转绘输入）。
10. **工作区有未提交变更**（见 §11），改造前先确认基线。

---

## 11. 改造者必读（当前状态快照）

- **Git 基线**：仓库 7 个提交，最近 `88cb106 feat: 一页纸项目摘要…`。初始提交即"建立版本控制回滚基线（密钥已外置并被忽略）"。
- **未提交的修改**（`git status` 显示 M）：`package.json` / `package-lock.json`、`Pattern3D.vue`、`PatternPreview.vue`、`AppHeader.vue`、`grammar-export.ts`、`pattern-data.ts`、三个 locales、`router/index.ts`、`HandView.vue`、`vite.config.ts`——这批改动是 **2026-07-29 之后"答辩观感 + AR 集成"工作的一部分**（README/CHANGELOG 描述的状态比 git HEAD 新）。**接手先 `git diff` 看这批改动，必要时先提交或建立分支**。
- **未跟踪**：`deploy.zip`、`deploy/`、`deploy1/`、根目录 `ArView.vue`（空文件残留）、`.reasonix/`、截图 png。
- **开发命令**：`npm run dev` / `npm run build`（vue-tsc 类型检查 + vite build）/ `npm run preview`。
- **环境变量**：`VITE_COMFY_URL`（配置后转绘走真实 ComfyUI）。
- **文档优先读**：README.md → ARCHITECTURE.md（本文）→ DESIGN_SYSTEM.md → CHANGELOG.md；方案/决策史在 `yqkz/*.md`（AR集成方案、重构技术方案、构建记录系列、全新技术方案与实现策略）。
- **改动红线**：① 色彩铁律别破（靛蓝/朱砂语义）；② 纯函数核心（`src/core/`）保持无 UI 依赖；③ mock→真实切换的接口契约（`RepaintParams`/`RepaintResult`）别改；④ 明信片/AR 的像素同源设计别破坏；⑤ `stateFromQuery` 的口径 `/hand` `/ar` 共用；⑥ 减动效尊重；⑦ 演示模式（答辩场景）不能退化。
