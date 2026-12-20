import { mkdirSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

// 构建后（postbuild）从 papercut-ai master 拉取旧版单文件页面到 dist/legacy，随 Pages 一起发布。
// 不依赖 git；任何异常写入 _sync.log 并由 curl 可查，不阻断旧站构建。
const dist = resolve(process.cwd(), 'dist')
const target = join(dist, 'legacy')
mkdirSync(join(target, 'story', 'lib'), { recursive: true })

const RAWS = 'https://raw.githubusercontent.com/esong8952/papercut-ai/master/'
const map = [
  ['纹样语法实验室-概念原型.html', 'concept.html'],
  ['yqkz/index.html', 'v1.html'],
  ['yqkz/index-v2.html', 'v2.html'],
  ['yqkz/index-v3.html', 'v3.html'],
  ['yqkz/index-v4.html', 'v4.html'],
  ['yqkz/index-v5.html', 'v5.html'],
  ['yqkz/index-ar.html', 'ar.html'],
  ['故事页/index.html', 'story/index.html'],
  ['故事页/一刀的一生.html', 'story/一刀的一生.html'],
  ['故事页/一张纸的千年.html', 'story/一张纸的千年.html'],
  ['故事页/薪火之危.html', 'story/薪火之危.html'],
  ['故事页/lib/gsap.min.js', 'story/lib/gsap.min.js'],
  ['故事页/lib/ScrollTrigger.min.js', 'story/lib/ScrollTrigger.min.js'],
]

const log = []
for (const [from, to] of map) {
  try {
    const res = await fetch(RAWS + encodeURI(from), { headers: { 'user-agent': 'yqkz-pages-sync' } })
    if (!res.ok) throw new Error('HTTP ' + res.status)
    const buf = Buffer.from(await res.arrayBuffer())
    writeFileSync(join(target, to), buf)
    log.push(`OK ${res.status} ${buf.length} ${from} -> ${to}`)
  } catch (error) {
    log.push(`FAIL ${from}: ${error && error.message ? error.message : error}`)
  }
}
writeFileSync(join(target, '_sync.log'), log.join('\n') + '\n')
console.log(log.join('\n'))
