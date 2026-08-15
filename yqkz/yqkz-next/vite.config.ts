import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import UnoCSS from 'unocss/vite'
import { resolve } from 'node:path'

export default defineConfig({
  plugins: [vue(), UnoCSS()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
    },
  },
  css: {
    preprocessorOptions: {
      // Ensure CSS custom properties are global
    },
  },
  optimizeDeps: {
    // mind-ar 只走 dist 预打包产物（已是 ESM，tfjs 与 worker 内联），无需再过一道依赖
    // 预打包；而它的 src/ 源码用了 `?worker&inline`，预打包器认不出会直接报错
    exclude: ['mind-ar'],
  },
})
