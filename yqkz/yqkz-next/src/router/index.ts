import { createRouter, createWebHashHistory } from 'vue-router'

// 3+1 结构：语法实验室（核心）/ AI 转绘 / 成果对比 / 关于
const routes = [
  { path: '/', name: 'lab', component: () => import('@/views/LabView.vue') },
  { path: '/repaint', name: 'repaint', component: () => import('@/views/RepaintView.vue') },
  { path: '/compare', name: 'compare', component: () => import('@/views/CompareView.vue') },
  { path: '/about', name: 'about', component: () => import('@/views/AboutView.vue') },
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
