import { defineConfig, presetUno, presetAttributify } from 'unocss'

export default defineConfig({
  presets: [presetUno(), presetAttributify()],
  theme: {
    colors: {
      bg: 'var(--bg)',
      'bg-2': 'var(--bg-2)',
      'bg-3': 'var(--bg-3)',
      'bg-card': 'var(--bg-card)',
      ink: 'var(--ink)',
      'ink-2': 'var(--ink-2)',
      'ink-3': 'var(--ink-3)',
      accent: 'var(--accent)',
      'accent-l': 'var(--accent-l)',
    },
  },
})
