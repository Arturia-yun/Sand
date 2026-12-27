import { useRef, useState } from 'react'
import { NativeSelect } from '@mantine/core'
import { MountainSnow } from 'lucide-react'
import { loadMap, maps, scaleBar } from './scene/maps.js'
import { createTerrain } from './scene/terrain.js'
import World from './scene/World.jsx'
import CameraToolbar from './ui/CameraToolbar.jsx'
import HelpPanel from './ui/HelpPanel.jsx'
import styles from './ui/MapOverlay.module.css'

export default function App() {
  const controls = useRef(null)
  const [surface, setSurface] = useState(() => ({ preset: maps[0], geometry: createTerrain() }))
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(false)
  const [zoom, setZoom] = useState(null)
  const { preset } = surface
  const scale = zoom && scaleBar(zoom)

  async function switchMap(event) {
    const next = maps.find(map => map.id === event.currentTarget.value)
    setError(false)
    setLoading(true)
    try {
      setSurface(await loadMap(next))
    } catch {
      setError(true)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main aria-label="3D 地图沙盘">
      <World controls={controls} surface={surface} onZoom={setZoom} />
      <header className={styles.header}>
        <h1><MountainSnow size={32} />SAND</h1>
        <NativeSelect className={styles.maps} aria-label="切换地图" value={preset.id}
          disabled={loading} onChange={switchMap}>
          {maps.map(map => <option key={map.id} value={map.id}>{map.name}</option>)}
        </NativeSelect>
        <span className={styles.extent}>{preset.widthKm} × {preset.depthKm} 公里</span>
        <HelpPanel />
      </header>
      {loading && <div className={styles.status} role="status">正在加载地图…</div>}
      {error && <div className={styles.status} role="alert">地图加载失败，已保留原地图，请重试。</div>}
      {scale && <div className={styles.scale} style={{ width: scale.pixels }}>{scale.km} 公里</div>}
      <CameraToolbar
        onZoomOut={() => controls.current?.dollyOut(0.8)}
        onZoomIn={() => controls.current?.dollyIn(0.8)}
        onTopView={() => {
          const map = controls.current
          map?.rotateUp(map.getPolarAngle())
        }}
        onReset={() => controls.current?.reset()}
      />
    </main>
  )
}
