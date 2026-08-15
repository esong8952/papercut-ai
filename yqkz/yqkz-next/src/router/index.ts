import { createRouter, createWebHashHistory } from 'vue-router'

// 3+1 结构：语法实验室（核心）/ AI 转绘 / 成果对比 / 关于；/hand 为扫码落地的裸页
const routes = [
  { path: '/', name: 'lab', component: () => import('@/views/LabView.vue') },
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
