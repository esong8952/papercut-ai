<script setup lang="ts">
/* 项目属性落款：国创项目正式性标识，挂在成果对比 / 关于两个浏览型长页面底部
   信息与申报书口径一致；朱砂只用于四角十字（品牌符号），其余走墨色层级 */
import { CURRENT_PHASE } from '@/data/phases'

const YEAR = '2026'
/* 研究阶段与路线图同源（data/phases.ts），推进后落款自动跟随 */
const phaseLabel = `第${CURRENT_PHASE.no}期 · ${CURRENT_PHASE.name}`
</script>

<template>
  <footer class="proj-footer">
    <span class="pf-cross tl" aria-hidden="true"></span>
    <span class="pf-cross tr" aria-hidden="true"></span>
    <span class="pf-cross bl" aria-hidden="true"></span>
    <span class="pf-cross br" aria-hidden="true"></span>

    <p class="pf-badge">国家级大学生创新创业训练计划项目</p>
    <p class="pf-name">AI 语义操作视角下乐清细纹刻纸数字化保护与活化设计</p>
    <dl class="pf-meta">
      <div class="pm"><dt>项目类别</dt><dd>创新训练项目</dd></div>
      <div class="pm"><dt>研究阶段</dt><dd>{{ phaseLabel }}</dd></div>
      <div class="pm"><dt>技术路线</dt><dd>纹样语法体系 → LoRA 训练 → 传承人评判</dd></div>
    </dl>
    <p class="pf-foot">YUEQING FINE-LINE PAPERCUT × AI · {{ YEAR }}</p>
  </footer>
</template>

<style scoped>
.proj-footer {
  position: relative;
  max-width: 720px;
  margin: 56px auto 0;
  padding: 26px 28px 22px;
  border: 1px solid var(--ink-4);
  background: var(--bg-card);
  text-align: center;
}

/* 四角朱砂十字：全站装裱符号 */
.pf-cross { position: absolute; width: 9px; height: 9px; }
.pf-cross::before, .pf-cross::after { content: ""; position: absolute; background: var(--red); }
.pf-cross::before { left: 4px; top: 0; width: 1px; height: 9px; }
.pf-cross::after { left: 0; top: 4px; width: 9px; height: 1px; }
.pf-cross.tl { left: -5px; top: -5px; }
.pf-cross.tr { right: -5px; top: -5px; }
.pf-cross.bl { left: -5px; bottom: -5px; }
.pf-cross.br { right: -5px; bottom: -5px; }

.pf-badge { display: inline-block; border: 1px solid var(--ink-2); padding: 5px 14px; font-family: var(--font-cn); font-size: 11px; letter-spacing: 4px; color: var(--ink-2); }
.pf-name { margin-top: 12px; font-family: var(--font-cn); font-size: 14px; letter-spacing: 2px; color: var(--ink); }

.pf-meta { margin-top: 16px; display: flex; justify-content: center; flex-wrap: wrap; gap: 8px 28px; }
.pm { display: flex; gap: 8px; align-items: baseline; }
.pm dt { font-family: var(--font-cn); font-size: 11px; letter-spacing: 2px; color: var(--ink-3); }
.pm dt::after { content: "·"; margin-left: 8px; color: var(--ink-4); }
.pm dd { font-family: var(--font-cn); font-size: 11px; letter-spacing: 1px; color: var(--ink-2); }

.pf-foot { margin-top: 16px; border-top: 1px solid var(--ink-4); padding-top: 12px; font-family: var(--font-mono); font-size: 9px; letter-spacing: 3px; color: var(--ink-3); text-transform: uppercase; }

@media (max-width: 640px) {
  .proj-footer { margin: 40px 14px 0; padding: 20px 16px 16px; }
  .pf-name { font-size: 12.5px; letter-spacing: 1px; }
  .pf-meta { flex-direction: column; gap: 6px; align-items: center; }
}
</style>
