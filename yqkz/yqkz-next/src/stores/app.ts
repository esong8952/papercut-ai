import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ThemeMode } from '@/types/editor'

export const useAppStore = defineStore('app', () => {
  const currentPage = ref('home')
  const theme = ref<ThemeMode>(
    (localStorage.getItem('yqkz-theme') as ThemeMode) || 'light'
  )
  const locale = ref(localStorage.getItem('yqkz-locale') || 'zh-CN')
  const textScale = ref(localStorage.getItem('yqkz-text-scale') || 'normal')
  /** 演示模式：URL ?demo 或 Ctrl+Shift+D 开关，开启后大字号 + 全站预填饱满数据 */
  const demoMode = ref(new URLSearchParams(window.location.search).has('demo'))

  function setTheme(mode: ThemeMode) {
    theme.value = mode
    localStorage.setItem('yqkz-theme', mode)
    applyTheme()
  }

  function applyTheme() {
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
    const isDark = theme.value === 'dark' || (theme.value === 'auto' && prefersDark)
    document.documentElement.dataset.theme = isDark ? 'dark' : 'light'
  }

  function setLocale(loc: string) {
    locale.value = loc
    localStorage.setItem('yqkz-locale', loc)
  }

  function setTextScale(scale: string) {
    textScale.value = scale
    localStorage.setItem('yqkz-text-scale', scale)
    document.documentElement.dataset.scale = scale === 'normal' ? '' : scale
  }

  /** 演示模式开关：大字模式跟随切换（不写 localStorage，退出演示恢复日常设置） */
  function setDemoMode(on: boolean) {
    demoMode.value = on
    document.documentElement.dataset.demo = on ? 'on' : ''
    document.documentElement.dataset.scale = on ? 'large' : (textScale.value === 'normal' ? '' : textScale.value)
  }

  function toggleDemoMode() {
    setDemoMode(!demoMode.value)
  }

  // Initialize theme on load
  applyTheme()
  const mq = window.matchMedia('(prefers-color-scheme: dark)')
  mq.addEventListener('change', applyTheme)
  if (demoMode.value) setDemoMode(true)

  return { currentPage, theme, locale, textScale, demoMode, setTheme, setLocale, setTextScale, setDemoMode, toggleDemoMode, applyTheme }
})
