import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ThemeMode } from '@/types/editor'

export const useAppStore = defineStore('app', () => {
  const currentPage = ref('home')
  const theme = ref<ThemeMode>(
    (localStorage.getItem('yqkz-theme') as ThemeMode) || 'auto'
  )
  const locale = ref(localStorage.getItem('yqkz-locale') || 'zh-CN')
  const textScale = ref(localStorage.getItem('yqkz-text-scale') || 'normal')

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

  // Initialize theme on load
  applyTheme()
  const mq = window.matchMedia('(prefers-color-scheme: dark)')
  mq.addEventListener('change', applyTheme)

  return { currentPage, theme, locale, textScale, setTheme, setLocale, setTextScale, applyTheme }
})
