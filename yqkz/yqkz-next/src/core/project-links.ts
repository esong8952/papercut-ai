/* ================================================================
   项目对外链接单一来源，三层口径：
   SITE_URL  线上正式站点 —— 二维码/深链一律钉死它：打印物（明信片、
            A4 摘要）与转发的分享卡不随导出时的访问环境变化
   REPO_URL  开源仓库 —— 关于页链接卡
   换域名/开源时只改这两个常量。
   ================================================================ */

import type { LabState } from './pattern-data'

/** 线上正式站点（暂定千问办公通道域名，2026-08-16 用户提供；换正式域名改这里） */
export const SITE_URL = 'https://ku8xen45.qwenwork.host'

// TODO: 开源后替换为正式仓库地址
export const REPO_URL = 'https://github.com'

/** 深链基址：去尾斜杠，hash 路由挂在根路径 */
const LINK_BASE = SITE_URL.replace(/\/$/, '')

/** 掌上观纹深链：/#/hand?f=&m=&c=，评委手机扫码全屏看 3D */
export function handUrlFor(state: LabState): string {
  return `${LINK_BASE}/#/hand?f=${state.frame}&m=${state.mid}&c=${state.core}`
}

/** AR 实景观纹深链：/#/ar?f=&m=&c=，明信片二维码用（打印物，必须钉线上） */
export function arUrlFor(state: LabState): string {
  return `${LINK_BASE}/#/ar?f=${state.frame}&m=${state.mid}&c=${state.core}`
}
