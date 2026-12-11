import { createRouter, createWebHashHistory } from 'vue-router'

// 冲击力版：首页 = 叙事页（暗场展厅），实验室移到 /lab；/stage 保留并跳回首页
const routes = [
  { path: '/', name: 'stage', component: () => import('@/views/StageView.vue'), meta: { bare: true } },
  { path: '/lab', name: 'lab', component: () => import('@/views/LabView.vue') },
  { path: '/stage', redirect: '/' },
  { path: '/repaint', name: 'repaint', component: () => import('@/views/RepaintView.vue') },
  { path: '/compare', name: 'compare', component: () => import('@/views/CompareView.vue') },
  { path: '/about', name: 'about', component: () => import('@/views/AboutView.vue') },
  // 掌上观纹：评委手机扫码入口，bare = 不挂全站 header/面包屑
  { path: '/hand', name: 'hand', component: () => import('@/views/HandView.vue'), meta: { bare: true } },
  // 实景观纹：明信片二维码落地页（摄像头叠加 + 明信片图像锚定）
  { path: '/ar', name: 'ar', component: () => import('@/views/ArView.vue'), meta: { bare: true } },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

export default router
