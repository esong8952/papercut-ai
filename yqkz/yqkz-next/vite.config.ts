import { defineConfig, type Plugin } from 'vite'
import vue from '@vitejs/plugin-vue'
import UnoCSS from 'unocss/vite'
import fs from 'node:fs'
import { join, normalize, resolve, sep } from 'node:path'

/* dev 下把 /story/ 映射到仓库根的「故事页/」目录。
   线上由 make_deploy.py 把故事页复制进发布包 story/，dev 服务器没有这一步，
   没有本插件时顶栏"故事"在本地 404。仅 serve 生效，绝不进构建产物，
   也就不会与 make_deploy 的 copytree 撞目录。 */
function storyDevPlugin(): Plugin {
  return {
    name: 'story-dev-server',
    apply: 'serve',
    configureServer(server) {
      const storyDir = resolve(__dirname, '../../故事页')
      const mime: Record<string, string> = {
        '.html': 'text/html; charset=utf-8',
        '.js': 'text/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8',
        '.json': 'application/json; charset=utf-8',
        '.png': 'image/png',
        '.svg': 'image/svg+xml',
        '.woff2': 'font/woff2',
      }
      server.middlewares.use('/story', (req, res, next) => {
        // 浏览器会把中文文件名（薪火之危.html 等）编码后发来，先解码再映射
        let urlPath = decodeURIComponent((req.url ?? '/').split('?')[0])
        if (urlPath.endsWith('/')) urlPath += 'index.html'
        const file = join(storyDir, normalize(urlPath).replace(/^([\\/])+/, ''))
        if (!file.startsWith(storyDir + sep)) return next()
        if (!fs.existsSync(file) || !fs.statSync(file).isFile()) return next()
        res.setHeader('Content-Type', mime[file.slice(file.lastIndexOf('.'))] ?? 'application/octet-stream')
        fs.createReadStream(file).pipe(res)
      })
    },
  }
}

export default defineConfig({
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
