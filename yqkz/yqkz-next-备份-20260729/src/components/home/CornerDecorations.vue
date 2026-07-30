<template>
  <div class="corners" aria-hidden="true">
    <span class="corner tl" />
    <span class="corner tr" />
    <span class="corner bl" />
    <span class="corner br" />
    <span class="deco-top">◇ ◆ ◇</span>
    <span class="deco-bottom">◇ ◆ ◇</span>
  </div>
</template>

<style scoped>
.corners { position: absolute; inset: 0; pointer-events: none; z-index: 1; }
.corner {
  position: absolute; width: 24px; height: 24px;
  border-color: var(--accent); border-style: solid; opacity: 0.2;
}
.tl { top: 48px; left: 48px; border-width: 1px 0 0 1px; }
.tr { top: 48px; right: 48px; border-width: 1px 1px 0 0; }
.bl { bottom: 48px; left: 48px; border-width: 0 0 1px 1px; }
.br { bottom: 48px; right: 48px; border-width: 0 1px 1px 0; }
.deco-top, .deco-bottom {
  position: absolute; left: 50%; transform: translateX(-50%);
  font-size: 10px; color: var(--ink-4); letter-spacing: 6px; opacity: 0.3;
}
.deco-top { top: 52px; }
.deco-bottom { bottom: 52px; }
</style>
