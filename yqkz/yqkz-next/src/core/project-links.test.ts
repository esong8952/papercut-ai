/* 链接层用例：深链一律钉死线上正式地址（打印物/转发场景不随访问环境变） */

import { describe, expect, it } from 'vitest'
import { DEFAULT_STATE } from './pattern-data'
import { REPO_URL, SITE_URL, arUrlFor, handUrlFor } from './project-links'

describe('project-links 深链口径', () => {
  it('掌上观纹深链以线上站点为基址，含三圈层参数', () => {
    const url = handUrlFor(DEFAULT_STATE)
    expect(url.startsWith(SITE_URL)).toBe(true)
    expect(url).toContain('#/hand?f=juchi&m=yueya&c=tianzi')
  })

  it('AR 深链同样钉死线上（明信片是打印物，地址不得指向导出环境）', () => {
    const url = arUrlFor(DEFAULT_STATE)
    expect(url.startsWith(SITE_URL)).toBe(true)
    expect(url).toContain('#/ar?f=juchi&m=yueya&c=tianzi')
  })

  it('线上地址与仓库地址分属两个常量（换域名/开源互不影响）', () => {
    expect(SITE_URL).toMatch(/^https:\/\/.+[^/]$/)
    expect(REPO_URL).toMatch(/^https:\/\//)
  })
})
