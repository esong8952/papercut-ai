import { defineConfig, type Plugin } from 'vite'
import vue from '@vitejs/plugin-vue'
import UnoCSS from 'unocss/vite'
import { resolve } from 'node:path'
import { createReadStream, existsSync, statSync } from 'node:fs'

// 故事页是独立 HTML（源在 ../故事页，发布时由 make_deploy.py 并入 /story/）。
// 开发服务器默认没有这个路径，会回退到主入口把实验室渲染出来；这里只在 dev 下映射过去，
// 不影响构建产物与发布包。
function storyDevPlugin(): Plugin {
  const root = resolve(__dirname, '../../故事页')
  const types: Record<string, string> = {
    html: 'text/html; charset=utf-8',
    js: 'text/javascript; charset=utf-8',
    css: 'text/css; charset=utf-8',
    png: 'image/png',
    jpg: 'image/jpeg',
    jpeg: 'image/jpeg',
    svg: 'image/svg+xml',
    woff2: 'font/woff2',
  }
  return {
    name: 'story-dev',
    configureServer(server) {
      server.middlewares.use('/story', (req, res, next) => {
        if (!existsSync(root)) return next()
        let urlPath = '/'
        try {
          urlPath = decodeURIComponent((req.url || '/').split('?')[0])
        } catch {
          return next()
        }
        let file = resolve(root, '.' + (urlPath === '/' ? '/index.html' : urlPath))
        if (!file.startsWith(root)) return next()
        if (existsSync(file) && statSync(file).isDirectory()) file = resolve(file, 'index.html')
        if (!existsSync(file) || !statSync(file).isFile()) return next()
        const ext = file.split('.').pop()?.toLowerCase() ?? ''
        res.setHeader('Content-Type', types[ext] ?? 'application/octet-stream')
        createReadStream(file).pipe(res)
      })
    },
  }
}

export default defineConfig({
  // GitHub Pages 部署在 /<仓库名>/ 子路径下，由工作流注入 VITE_BASE；本地与 Vercel 保持 '/'
  base: process.env.VITE_BASE || '/',
  plugins: [vue(), UnoCSS(), storyDevPlugin()],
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
