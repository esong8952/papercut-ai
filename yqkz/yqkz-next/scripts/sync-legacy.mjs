import { execFileSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'

// 构建后把 master 分支的旧版单文件页面复制到 dist/legacy（由 Pages workflow 一并发布）。
// 任何异常只告警不抛出，避免影响线上站构建。
try {
  const dist = resolve(process.cwd(), 'dist')
  const target = join(dist, 'legacy')
  const tmp = mkdtempSync(join(tmpdir(), 'pc-legacy-'))
  execFileSync('git', ['clone', '--depth', '1', '--branch', 'master', 'https://github.com/esong8952/papercut-ai.git', tmp], { stdio: 'inherit' })
  mkdirSync(join(target, 'story'), { recursive: true })
  const copies = [
    ['纹样语法实验室-概念原型.html', 'concept.html'],
    ['yqkz/index.html', 'v1.html'],
    ['yqkz/index-v2.html', 'v2.html'],
    ['yqkz/index-v3.html', 'v3.html'],
    ['yqkz/index-v4.html', 'v4.html'],
    ['yqkz/index-v5.html', 'v5.html'],
    ['yqkz/index-ar.html', 'ar.html'],
  ]
  for (const [from, to] of copies) {
    const src = join(tmp, from)
    if (existsSync(src)) cpSync(src, join(target, to))
    else console.warn('[legacy] missing', from)
  }
  const story = join(tmp, '故事页')
  if (existsSync(story)) cpSync(story, join(target, 'story'), { recursive: true })
  console.log('[legacy] copied:', readdirSync(target).join(', '))
} catch (error) {
  console.warn('[legacy] skipped:', error && error.message ? error.message : error)
}
