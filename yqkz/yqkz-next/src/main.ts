import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createI18n } from 'vue-i18n'
import router from './router'
import App from './App.vue'

import 'uno.css'

/* 字体自托管（不依赖现场网络，也不赌评委机器装了什么字体）
   中英文用可变字体：单文件覆盖 wght 100-900，且按 unicode-range 分片，
   浏览器只拉取页面实际用到的汉字分片；IBM Plex Mono 无可变版，取 latin 静态字重 */
import '@fontsource-variable/noto-serif-sc'
import '@fontsource-variable/cormorant-garamond'
import '@fontsource-variable/cormorant-garamond/wght-italic.css'
import '@fontsource/ibm-plex-mono/latin-400.css'
import '@fontsource/ibm-plex-mono/latin-500.css'

import './styles/tokens.css'
import './styles/base.css'

import zhCN from './locales/zh-CN.json'
import en from './locales/en.json'
import ja from './locales/ja.json'

const i18n = createI18n({
  legacy: false,
  locale: localStorage.getItem('yqkz-locale') || 'zh-CN',
  fallbackLocale: 'zh-CN',
  messages: { 'zh-CN': zhCN, en, ja },
})

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(i18n)
app.mount('#app')
