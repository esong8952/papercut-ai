/* ================================================================
   mind-ar 的最小类型声明。
   走官方预打包产物 dist/mindar-image.prod.js：Controller 与 Compiler 都在
   里面，tfjs 与 worker 已内联。不走 src/ 源码有两个原因 ——
   · 源码用 `?worker&inline` 导入，Vite 依赖预打包直接报 UNLOADABLE_DEPENDENCY；
   · 源码带 CJS 依赖（long 等），排除预打包后浏览器里会 `module is not defined`。
   官方 MindARThree 一并绕开：它引用 three r152 已移除的 sRGBEncoding。
   ================================================================ */

declare module 'mind-ar/dist/mindar-image.prod.js' {
  export interface ControllerUpdate {
    type: 'updateMatrix'
    targetIndex: number
    /** 列主序 4×4；null 表示该目标本帧丢失 */
    worldMatrix: number[] | null
  }

  export interface ControllerOptions {
    inputWidth: number
    inputHeight: number
    onUpdate?: ((data: ControllerUpdate) => void) | null
    maxTrack?: number
    /** One-Euro 滤波：越小越稳但越迟滞 */
    filterMinCF?: number | null
    filterBeta?: number | null
    warmupTolerance?: number | null
    missTolerance?: number | null
    debugMode?: boolean
  }

  export class Controller {
    constructor(options: ControllerOptions)
    inputWidth: number
    inputHeight: number
    addImageTargetsFromBuffer(buffer: ArrayBuffer | Uint8Array): {
      dimensions: [number, number][]
    }
    /** 预热 GPU kernel，须在 processVideo 之前调 */
    dummyRun(input: HTMLVideoElement | HTMLCanvasElement): void
    /** 列主序 4×4 GL 投影矩阵 */
    getProjectionMatrix(): number[]
    processVideo(input: HTMLVideoElement): void
    stopProcessVideo(): void
    dispose(): void
  }

  export class Compiler {
    /** progressCallback 收 0~100 */
    compileImageTargets(
      images: (HTMLImageElement | HTMLCanvasElement)[],
      progressCallback: (percent: number) => void,
    ): Promise<unknown[]>
    /** msgpack 编码的特征数据，等价于官方离线 .mind 文件内容 */
    exportData(): Uint8Array
  }
}
