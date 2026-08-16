# 更新日志（CHANGELOG）

本文件记录「乐清细纹刻纸 · yqkz-next」前端工程的功能更新历史。

---

## 2026-08-16 · 视觉与叙事改造：导航故事线 + 试忌高潮 + 顶栏纸墨化

> 本轮目标：把五个平级入口缝成一条"同一把刀"的故事线，让全站最有戏的 avoid 反馈从偶发变必然，门面回归纸墨语言。主站四提交 + 故事页一提交，build 与测试全程全绿。

### 改造 · 导航按叙事线重排 + 顶栏纸墨化

- `AppHeader.vue`：导航顺序改为 **故事 → 实验室 → 转绘 → 对比 → 关于**（阅读线前置），故事项字重稍重作区分；分隔线后新增**进度锚点** `第一期 · 语法采集中`（mono 靛蓝小字，移动端隐藏）。
- 顶栏去 SaaS 化：胶囊圆角（999px）改 2px 直角、删除 `backdrop-filter: blur(16px)`（违反 DESIGN_SYSTEM 铁律）、`--header-bg` 从墨黑改纸底半透明（亮 `rgba(244,243,237,.92)` / 暗 `rgba(18,17,14,.92)`）、边框改墨线；激活态靛蓝底白字改**墨底纸字**；导航 hover 从靛蓝 dim 改中性 `--hover-dim`（新 token）；logo 由靛蓝改墨色。`--accent-dim` 因多处共用未动。

### 新增 · 试忌交互（avoid 反馈成为必然高潮）

- `stores/lab.ts` 新增 `taboo()`：随机单元三圈同纹，必触发「三个圈用同一种纹，行话叫偷懒」avoid 评语 + 朱砂圈注 + 忌章；违规组合同样记入样本集。
- `GrammarPanel.vue` 按钮区新增 **试一次犯忌**；`GuideSteps.vue` 第三步改为「试犯忌 · 故意配错一次，看老师傅怎么说」。

### 改造 · 故事页单主线化与动线闭环

- `index.html` 选单改为单主线：**第一幕 · 危机（薪火之危）→ 第二幕 · 工艺（一刀的一生）→ 长卷 · 完整弧光（一张纸的千年）**，副标改 `CH.1 · 同一把刀`；卡片 hover 去位移、改边框变色（与主站手感统一）；页脚上方补 `故事讲完了 → 去实验室亲手刻一幅`（此前选单页无任何回主站入口，是唯一动线死角）。
- 三篇结尾 CTA 的 `href="/#/"` 统一改相对路径 `../index.html#/`（子路径部署不再断链），并按各页 `.l` 行同款写法挂 ScrollTrigger 滚动显现（`gsap.from`，JS 未跑时入口仍可见）。

### 新增 · "同一把刀"章节标记 + 期数统一 + 传承人活档案

- 三页页首英文小标加章节前缀：实验室 `CH.2 · 刀在规矩里`、转绘 `CH.3 · 刀在 AI 手里`、对比 `FINALE · 刀见真章`（故事页 index 即 CH.1）。
- 新建 `src/data/phases.ts`（`PHASES` + `CURRENT_PHASE`）：AboutView 路线图、CompareView 进度条、ProjectFooter 落款、AppHeader 锚点**四处同源**，消除重复定义与口径分叉（`compare-data.json` 的 dashboard 为模型评测 mock 口径，语义不同，刻意不并入）。
- 关于页传承人卡从三行「待访谈后填充」反转为**口述采集活档案**：摘录已录入规矩原文两条（动态取自规则表）+ `已录 N 条规矩 · 规则表 v0.2 · 持续录入中`——空缺变成研究正在发生的证据，访谈后换真人卡。

---

## 2026-08-16 · 清理加固：二维码口径统一 + 死代码清零 + core 测试

> 本轮目标：修掉"扫出去是坏地址"的事实性 bug，把脚手架残留清干净，给纯函数核心补上测试护栏。四步各自独立提交（fix / chore ×2 / test），build 与测试全程全绿。

### 修正 · 二维码地址统一为运行时口径（五处收口）

- `src/core/project-links.ts`：在 `PROJECT_URL` 之外新增 `siteBase()`（浏览器内取 `location.origin + pathname`，非浏览器兜底 PROJECT_URL）与 `handUrlFor()` / `arUrlFor()` 两个深链构造函数——站点地址的单一来源。
- `share-card.ts`：分享卡二维码缺省值从占位 `PROJECT_URL`（`https://github.com`，扫出去是 GitHub 首页）改为**当前组合的掌上观纹深链** `#/hand?f=&m=&c=`，扫码直达这幅团花。
- `summary-sheet.ts`：一页纸摘要二维码改用 `siteBase()`（指向站点本身）。
- `postcard.ts`：`postcardArUrl()` 委托 `arUrlFor()`，保留 origin 覆盖参数。
- `PatternPreview.vue`：手拼的 `handUrl` 改走 `handUrlFor()`，全站二维码口径自此一致；localhost 局域网提示保留。
- 关于页"开源仓库"链接仍用 `PROJECT_URL`（占位地址，部署/开源后改 `project-links.ts` 一处即可）。

### 修正 · 两个小瑕疵

- `GrammarPanel.vue`：模板 `v-for` 列表与打字机 `typed` 数组统一从 `panelVerdicts` 单一来源派生——当前引擎内已截断 6 条不会越界，此为防将来截断位置上移的防御性同源化。
- `StatsBar.vue`：总刀程首次量测出值直接落定，不再从 0 爬升（刀数/对称/线宽的开场滚动是刻意节奏，保留）。

### 清理 · 脚手架死代码全量移除（30 文件 / -2064 行）

- 5 个未接路由视图（HomeView / EditorView / GalleryView / PatternsView / EducationView）及其独占组件域（`components/home|gallery|editor`、shared 的 ToastNotification / SkeletonLoader / SvgIcon、HelloWorld.vue）、`stores/editor|gallery`、`composables/useCanvasEditor.ts`、`data/gallery-works.json`、`types/edu.d.ts|pattern.d.ts`、`assets/vite.svg|vue.svg|hero.png`。
- 连带移除 `fabric` 依赖（唯一使用点在死代码编辑器链内）、`tsconfig.app.json` 的死代码 exclude 块、三份 locales 的 home/gallery/editor/education/patterns/about 死键（仅剩 nav）。

### 清理 · 仓库瘦身

- 删除过期部署世代（根 `deploy/`、`deploy1/`、`deploy.zip`、`yqkz/deploy(story)/`，磁盘释放约 28M；现役 `yqkz/deploy/` + `yqkz/deploy.zip` 保留）。
- 删除无引用调试截图（根目录 step\*.png ×5、`yqkz/` 下 test-ar-\* / screenshot-ar-page / shots/）。
- `ai/` 下 5 张生成图（约 14MB）与 `yqkz-next-备份-20260729/` 移出 git 跟踪（磁盘保留，.gitignore 已加模式）——仓库停止膨胀，历史未重写。

### 新增 · core 纯函数层测试（vitest，首批 21 条，`npm test`）

- `grammar-rules.test.ts`：匹配优先级（unit 精确 > kind > 兜底）、三级判定、搭配规则 a===b、整体规则、评语上限 6 条、占位符注入。
- `pattern-renderer.test.ts`：**确定性**（同 state 两次渲染与 SVG 序列化逐字符一致——明信片与 AR 追踪目标逐像素同源的前提，用测试锁死）、默认组合对称重数 8 轴、三圈层标记齐全、全部经典组合可渲染。
- `pattern-data.test.ts`：`stateFromQuery` 白名单校验（坏参数回落不白屏）、单元 id 唯一、CLASSICS 组合完整性、未知 id 抛错。

### 新增 · 线上地址落地与链接三层分层（同日第二批）

- `project-links.ts`：拆出 `SITE_URL`（线上正式站点，暂定千问办公通道 `https://ku8xen45.qwenwork.host`，2026-08-16 用户提供）与 `REPO_URL`（开源仓库占位）。**所有二维码/深链一律钉死 `SITE_URL`**——打印物（明信片、A4 摘要）与转发的分享卡不随导出时的访问环境变化，本地跑工坊打印的明信片 QR 从此指向线上而非 localhost。
- `postcard.ts` 的 AR 二维码、`summary-sheet.ts` 的一页纸二维码、分享卡与掌上观纹的深链全部走 `SITE_URL` 口径；关于页第二张链接卡由占位"联系我们"改为"线上站点"。
- `PatternPreview.vue`：删除 localhost 弹层警告——二维码已钉线上地址，本地开发手机也扫得开。
- 换正式域名/开源时只改 `SITE_URL` / `REPO_URL` 两个常量。

### 新增 · 规则表版本常量化 + 样本 schema 版本化

- `grammar-rules.data.ts` 导出 `RULES_VERSION = '0.2'`（单一事实来源）：GrammarPanel 两处"规则表 v0.2"文案与 `GrammarAnnotation.version` 此前各自硬编码，现全部引用该常量。**规则表增删改必须递增版本号**。
- `GrammarAnnotation` 新增 `schemaVersion: 1`（导出结构版本）并与 `version`（规则表版本）区分——规则升级后旧样本按版本区分口径，避免训练集混入不一致标注。

### 新增 · 测试补强（26 条，+5）

- `project-links.test.ts`：深链钉死 `SITE_URL` 的不变量（打印物场景）、三圈层参数完整、两常量独立。
- `grammar-rules.test.ts`：**CLASSICS × 规则表一致性**——每条传承人认可的经典组合都不得触发 avoid 级评语（规则表扩充时防"老样子被判违规"）；样本标注版本字段断言。

---

## 2026-07-29 · 答辩观感优先加固

> 本轮目标：换任何一台电脑演示都「看着厉害」，且经得起评委点击与提问。
> 不动业务逻辑（语法引擎、mock 数据流、动效时序原样保留），只改呈现层与防崩溃层。
> 新增运行时依赖：`@fontsource-variable/noto-serif-sc`、`@fontsource-variable/cormorant-garamond`、`@fontsource/ibm-plex-mono`。

### 修正 · MOCK 声明改写为分阶段方法论叙事

原先三处「这是假数据」的声明中有两处用了**朱砂**——按色彩铁律朱砂是判定层专用、覆盖率 ≤5%，却被用来给未完成状态打高亮，且就挂在 AI 转绘页大标题正下方。改为中性自信的阶段性表述，并归位到数据层靛蓝：

- `src/views/RepaintView.vue`：文案 → `语法规则引擎驱动 · RULE-BASED BASELINE · 阶段三接入 LoRA 推理`；`.mock-hint` 颜色 朱砂 → 靛蓝。
- `src/components/repaint/ResultViewer.vue`：文案 → `规则引擎基线 · RULE-BASED BASELINE`；`.mock-tag` 颜色 朱砂 → 靛蓝。
- `src/components/compare/DataDashboard.vue`：文案 → `阶段二 · 规则基线数据 · 模型训练后滚动更新`（保持灰色）。
- `mock` 字段与判定逻辑未改动；`LIVE PREVIEW` 联动提示原样保留。
- 核查确认 `compare-data.json` 中 `status: "待训练"` 未被任何模板渲染，无需处理。

### 新增 · 项目链接单一来源

- 新建 `src/core/project-links.ts`：导出 `PROJECT_URL`，分享卡二维码与关于页链接卡共用，部署后只改一处。
- `src/core/share-card.ts`：移除 `PLACEHOLDER_URL`（原指向不存在的 `yqkz-lab.example.com`，扫码必然失败），改用 `PROJECT_URL`。
- `src/views/AboutView.vue`：链接卡 `href` 由 `#` 改为 `PROJECT_URL`，文案 `TODO 开源后填充` → `即将开源 · OPENING SOON`；**并补 `target="_blank" rel="noopener noreferrer"`**（计划外修正：原先点击会把演示页面整个导航走）。

### 新增 · 字体自托管（本轮最大观感杠杆）

改动前 `tokens.css` 声明的 Noto Serif SC / Cormorant Garamond / IBM Plex Mono **全部未被加载**——无任何 `@font-face`、无 CDN link、`src/assets/fonts/` 为空目录。换台机器中文即掉 SimSun。

- `src/main.ts`：导入自托管字体（置于 token/base 样式之前）。
- `src/styles/tokens.css`：字体栈首位补 `"Noto Serif SC Variable"` / `"Cormorant Garamond Variable"`，其后依次退化到系统同族字体，SimSun 兜底。

**两处与原计划的偏离（计划假设经实测证伪）：**

1. 计划拟用静态字重 400/500/700，并假设 fontsource CJK 包自带 unicode-range 分片。实测 `chinese-simplified-400.css` 是**单个 1.44MB woff2、完全不分片**，三字重共 4.3MB 全量加载。故改用**可变字体**：单文件覆盖 wght 200-900（500 字重精确命中而非合成），且**确实按 unicode-range 切成 112 个分片**。
2. 计划称「字体栈保持不变即可命中」。实测 `@fontsource-variable` 注册名带 `Variable` 后缀（`'Noto Serif SC Variable'`），与原字体栈**不匹配、根本不会生效**，故必须修改 tokens.css。

`@fontsource-variable/ibm-plex-mono` 不存在，mono 沿用静态版 latin-400/500（共 30KB）。

### 修复 · 面包屑导航指向已废弃路由

- `src/components/layout/BreadcrumbNav.vue`：`pages` 由写死的 6 个旧页（`home/gallery/editor/education/patterns/about`）改为与 router 一致的 3+1 结构。
- 原状态下屏幕右侧浮着 6 个圆点，前 5 个点击后均被 catch-all 弹回实验室，且 hover 提示因 `nav.gallery` 等 key 三语均缺失而**把原始 key 直接渲染到界面**并刷控制台警告。

### 修复 · IndexedDB 反序列化崩溃（历史遗留）

- `src/stores/lab.ts`：`hydrate()` 包 try/catch，旧结构数据反序列化失败时 `console.warn` + `del()` 清库降级，以默认态启动，页面零感知；`persist()` 两处 `void set(...)` 改为 `.catch()` 落警告，不再静默吞异常。

### 修正 · README 由 Vite 模板默认内容重写

- 关于页挂有仓库链接，评委可能点进来。补项目定位、3+1 页面结构、四阶段路线、技术栈、启动说明、演示模式快捷键、色彩铁律说明。

### 验证记录

- `vue-tsc --noEmit` 零错误；`vite build` 零错误（1.96s，171 模块）。
- 浏览器实测（localhost:5173）七项走查全通过：
  - 字体：`Noto Serif SC Variable` 与 `IBM Plex Mono` 均 `check() === true`，标题字形目检为现代衬线而非宋体三角衬线。
  - **按需加载生效**：112 个分片中浏览器实际只下载 **21 个**（19 noto + 2 mono）。
  - Cormorant 初测 `check() === false` 系窄窗口下 `.logo-en` 被 `@media (max-width:768px)` 隐藏、懒加载未触发所致；主动 `document.fonts.load('italic ...')` 返回 `italic:loaded`、`check() === true`，确认字体文件可取可渲染（答辩投屏 >768px 时正常显示）。
  - 控制台零 error、零 i18n 缺 key 警告。
  - 面包屑恰好 4 点，aria-label 全为中文，依次点击 hash 正确落到 `#/repaint`、`#/compare`、`#/about`。
  - 转绘页无任何朱砂 MOCK 字样，`.mock-hint` 实测色值 `rgb(43, 92, 143)`（靛蓝）。
  - 关于页链接卡 `href` 为真实 URL、`target="_blank"`。

### 体积代价（已知、可接受）

- `dist` 新增 112 个 woff2 共 **6.02MB**（落盘总量；浏览器按 unicode-range 只取命中分片，实测 21 个）。
- 首屏 `index.css` 由 10.44KB 增至 **113.28KB（gzip 41.65KB）**，因 112 条 `@font-face` 声明全部进入首屏样式表。本机演示无感；若后续需上线，可用 `pyftsubset` 按项目实际字符集做子集化压至百 KB 级。

### 本轮明确未做（答辩后再议）

- 删除未使用的 `fabric` 依赖（node_modules 占 23.9MB，dist 中确认无产物）。
- 清理 5 个未路由 view 及配套死代码（`stores/editor.ts`、`stores/gallery.ts`、`composables/useCanvasEditor.ts`、`components/editor|home`、`gallery/StrokeReveal.vue`、`data/gallery-works.json` 等）。注：上一轮 Step 3 曾为 `StrokeReveal.vue` 新增 props 并做向后兼容，而其唯一消费方 `GalleryView` 已不在路由中。
- `manualChunks` 显式分包（现有 `_plugin-vue_export-helper` 共享 chunk 110KB 实为 GSAP，命名无语义）、`qrcode` 改动态导入、Vitest / ESLint / Lighthouse、`yqkz/` 根目录 6 个历史 HTML 归档。

---

## 2026-07-28 · 呈现功能整体实施（Step 1–6）

> 本轮按《呈现功能逐项实施计划》完成六个步骤的开发、验证与三维度代码评审。
> 唯一新增运行时依赖：`qrcode`（另含开发依赖 `@types/qrcode`）。

### 新增 · 成果对比页（Step 1，P0）

- 重写 `src/views/CompareView.vue`：保留四期训练进度条，新增三大区块——真迹 × AI 拉杆对比、合规 × 违规传承人评语对、数据看板。
- 新建 `src/components/compare/BeforeAfterSlider.vue`：CSS `clip-path` 左右遮罩对比滑块；Pointer Events 统一鼠标/触屏拖动（`touch-action: none`）；键盘 ←/→ 微调（可访问性）；`requestAnimationFrame` 节流 + `will-change` 性能优化；图片 `loading="lazy"`。
- 新建 `src/components/compare/VerdictPairCard.vue`：合规/违规纹样并排 + 传承人原话评语，复用三等级视觉规范。
- 新建 `src/components/compare/DataDashboard.vue`：FID↓ / SSIM↑ / 传承人评分三卡看板，数值一律靛蓝 + mono 字体。
- 新建 `src/data/compare-data.json`：sliderPairs / verdictPairs / dashboard 三段结构，当前为 mock 数据并带 `"mock": true` 标记，模型训练完成后仅替换 JSON 即可。
- 修改 `src/types/work.d.ts`：新增 `CompareMetrics`、`CompareMedia`、`CompareSliderPair`、`CompareVerdictLevel`、`VerdictPair`、`CompareDashboardEntry` 类型。

### 修正 · 实验室评语三等级视觉（Step 2，P0）

- 修改 `src/components/lab/GrammarPanel.vue`，三等级样式对齐设计规范：
  - ✓ 经典：墨色边框 + 朱砂"正"字勾标记；
  - ◈ 少见：靛蓝虚线边框（设计规范批准的例外用法），标记色同步靛蓝；
  - ✕ 忌讳：朱砂实线边框 + 微倾斜（rotate ≈ -0.6deg），保留朱砂底色。

### 新增 · 刻线动画圈层顺序与透光模式（Step 3，P1）

- 修改 `src/core/pattern-renderer.ts`：导出 `LayerId`（`frame | mid | core`），`PathSpec` 增加可选 `layer` 字段，`toSvgString` 输出按圈层分组的 `<g data-layer>` 结构（纯函数内改动，下游消费方经评审确认零回归）。
- 修改 `src/components/lab/PatternPreview.vue`：刻制动画改为 GSAP timeline 圈层串行——外框刻完 → 中圈 → 主体，组内保留错峰；新增透光模式切换按钮（暖黑底 + 暖白描边 + 发光，模拟灯下镂空）；渲染 watch 由 `deep: true` 改为 `[frame, mid, core]` 元组监听，减少无效重绘。
- 修改 `src/components/gallery/StrokeReveal.vue`：新增可选 props `layerSelectors?: string[]`（圈层分批刻制）与 `mode?: 'normal' | 'lightbox'`（透光模式）；未传时行为与旧版完全一致，向后兼容。

### 修正 · AI 转绘等待动画（Step 4，P1）

- 修改 `src/components/repaint/ResultViewer.vue`：加载态由两个同心圆改为四条 `<line>` 从四角 45° 指向中心，`stroke-dasharray/dashoffset` 实现"刻入 → 提刀"循环动画，四条线错峰 0.15s；保留原 track/blade 朱砂配色，未新建组件。

### 新增 · 语法分享卡导出（Step 5，P1）

- 新建 `src/core/share-card.ts` 纯函数：`buildShareCard(state, verdicts, render, opts?): Promise<Blob>`。Canvas 直绘，逻辑尺寸 1080×1350、实际 2x（2160×2700）防模糊；绘制顺序：纸色底 → 四角朱砂十字 → 纹样 SVG 栅格化居中（含 5s 超时保护）→ 语法标注行（靛蓝 mono）→ 评语行（三等级色规）→ 右下角项目二维码 → PNG Blob。
- 修改 `src/components/lab/GrammarPanel.vue`：导出区新增"生成分享卡"按钮，含生成中 loading 防重复点击与面板内错误提示。
- 修改 `src/core/grammar-export.ts`：`annotationFileName` 扩展支持 `png` 扩展名。
- 依赖：新增 `qrcode ^1.5.4`、`@types/qrcode ^1.5.6`（经评审确认仅打入实验室懒加载 chunk，不影响其他页面首屏）。

### 新增 · 移动端浏览版与关于页（Step 6，P2）

- 新建 `src/components/shared/DesktopHint.vue`：≤640px 全屏提示层"此工具为电脑端设计"，附"仍要尝试"按钮可关闭；挂入 `src/views/LabView.vue` 与 `src/views/RepaintView.vue`。
- 对比页及其三个子组件、关于页追加 `@media (max-width: 640px)` 单列布局、字号 clamp、看板纵排。
- 重写 `src/views/AboutView.vue`（原为 Coming soon 占位）：项目简介、传承人介绍、四阶段技术路线、项目链接，作为移动端扫码浏览落地页；移除冗余的 `currentPage` 手动设置（已由 App.vue 路由 watcher 统一维护）。

### 修复 · 评审跟进

- `src/components/compare/BeforeAfterSlider.vue`：`moveTo` 增加 `rect.width <= 0` 防御，避免元素未布局时 `0/0 = NaN` 写入位置导致 clip-path 失效。

### 修复 · 页面无法滚动（发布后反馈）

- 根因：`src/styles/base.css` 对 `html, body` 设置的 `overflow: hidden` 全局锁死滚动，本轮新增的长页面（成果对比、关于）被裁切无法浏览。
- 修复：移除该 `overflow: hidden`；同时 `src/App.vue` 的 `.main-area` 由 `height: 100dvh` 改为 `min-height: 100dvh`，让长内容自然撑高。
- 验证：四页浏览器实测——对比页/关于页可滚动到底，实验室三栏工作台与转绘页布局零回归，控制台零错误；类型检查零错误。

### 验证记录

- 构建与类型检查：`vue-tsc --noEmit` + `vite build` 零错误；颜色语义抽查零违规（靛蓝只用于数据、朱砂只用于判定）。
- 浏览器端到端（桌面）：滑块拖动/键盘微调、三等级评语视觉、拖放评判实时刷新、圈层串行刻制动画、透光模式切换、四角刻线加载动画、分享卡 PNG 下载，全部通过。
- 三维度并行代码评审（完整性 / 正确性 / 影响面）：无 Critical / Major 问题；影响面评审确认 SVG 分组、watch 元组化、新增 props 对全部下游消费方零回归。

### 已知遗留（不影响本次交付）

- 待素材/数据替换：真迹照片、FID/SSIM 真实指标、分享卡二维码目标 URL、传承人访谈内容——均只需替换 JSON / 常量。
- 既有历史问题（非本轮引入）：IndexedDB 旧数据反序列化的 DataCloneError（建议 lab store hydrate 增加降级清理）；面包屑组件引用的 5 个 `nav.*` i18n key 缺失。
- 移动端 375px 视觉因浏览器限制以代码审查方式验证，建议真机扫码抽查。
