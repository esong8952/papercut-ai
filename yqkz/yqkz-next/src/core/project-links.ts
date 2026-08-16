/* ================================================================
   项目对外链接单一来源
   深链（掌上观纹 / AR）、分享卡与摘要二维码、关于页链接共用此模块。
   站点地址一律运行时取当前访问地址（含子路径部署），浏览器外兜底
   PROJECT_URL；部署 / 开源后只改这一处常量。
   ================================================================ */

import type { LabState } from './pattern-data'

// TODO: 部署 / 开源后替换为正式项目地址（也用作关于页"开源仓库"链接）
export const PROJECT_URL = 'https://github.com'

/** 站点基址：浏览器内取当前访问地址（含子路径），非浏览器环境兜底 PROJECT_URL */
export function siteBase(): string {
  if (typeof location !== 'undefined') return location.origin + location.pathname
  return PROJECT_URL + '/'
}

/** 掌上观纹深链：#/hand?f=&m=&c=，评委手机扫码全屏看 3D */
export function handUrlFor(state: LabState): string {
  const base = siteBase().replace(/#.*$/, '')
  return `${base}#/hand?f=${state.frame}&m=${state.mid}&c=${state.core}`
}

/** AR 实景观纹深链：#/ar?f=&m=&c=，明信片二维码用 */
export function arUrlFor(state: LabState): string {
  const base = siteBase().replace(/#.*$/, '')
  return `${base}#/ar?f=${state.frame}&m=${state.mid}&c=${state.core}`
}
