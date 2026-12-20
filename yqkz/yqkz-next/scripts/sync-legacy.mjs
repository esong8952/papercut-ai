import { cpSync, existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

// 构建后把仓库里已有的旧版单文件页面复制到 dist/legacy，随 Pages 一并发布（不联网，直接本地复制）。
// 任何异常只记录到 _sync.log，不阻断构建。
const cwd = process.cwd()
const log = []
const target = join(resolve(cwd, 'dist'), 'legacy')
try {
  mkdirSync(join(target, 'story'), { recursive: true })
  const copies = [
    ['../../纹样语法实验室-概念原型.html', 'concept.html'],
    ['../index.html', 'v1.html'],
    ['../index-v2.html', 'v2.html'],
    ['../index-v3.html', 'v3.html'],
    ['../index-v4.html', 'v4.html'],
    ['../index-v5.html', 'v5.html'],
    ['../index-ar.html', 'ar.html'],
  ]
  for (const [from, to] of copies) {
    const src = resolve(cwd, from)
    if (existsSync(src)) {
      cpSync(src, join(target, to))
      log.push('OK ' + to + ' <- ' + from)
    } else {
      log.push('MISSING ' + from)
    }
  }
  const story = resolve(cwd, '../../故事页')
  if (existsSync(story)) {
    cpSync(story, join(target, 'story'), { recursive: true })
    log.push('OK story <- 故事页/.')
  } else {
    log.push('MISSING 故事页')
  }
} catch (error) {
  log.push('FATAL ' + (error && error.message ? error.message : error))
}
try {
  writeFileSync(join(target, '_sync.log'), log.join('\n') + '\n')
} catch (error) {
  console.log('log write failed', error)
}
console.log(log.join('\n'))
