/* ================================================================
   刻纸 3D 场景灯光（AR集成方案 §2.3）
   核心：背光穿透——模拟真实刻纸对光透光的美感。
   Phase 1 预览不投影（无地面），阴影留到 AR 场景再开。
   ================================================================ */
import type { Scene, DirectionalLight } from 'three'
import { loadThree } from '@/core/ar-loader'

export interface PapercutLights {
  backlight: DirectionalLight
  dispose: () => void
}

export function usePapercutScene() {
  /** 环境光 + 侧上方主光 + 背面透射光，返回背光句柄供呼吸动画用 */
  async function setupLighting(scene: Scene, lightboxMode = false): Promise<PapercutLights> {
    const T = await loadThree()

    // 环境光：柔和室内光；透光模式压暗突出背光
    const ambient = new T.AmbientLight(0xfff5e6, lightboxMode ? 0.5 : 1.1)
    scene.add(ambient)

    // 主光源：侧上方暖色平行光（模拟射灯）
    const keyLight = new T.DirectionalLight(0xffe8cc, lightboxMode ? 0.6 : 1.4)
    keyLight.position.set(2, 3, 4)
    scene.add(keyLight)

    // 背光（关键）：从纹样背后照射，光线越过镂空缝隙形成透射感
    const backlight = new T.DirectionalLight(0xffd696, lightboxMode ? 2.2 : 0.8)
    backlight.position.set(0, 0, -3)
    scene.add(backlight)

    return {
      backlight,
      dispose() {
        scene.remove(ambient, keyLight, backlight)
        ambient.dispose()
        keyLight.dispose()
        backlight.dispose()
      },
    }
  }

  return { setupLighting }
}
