import { useRef } from 'react'
import { MountainSnow } from 'lucide-react'
import World from './scene/World.jsx'
import CameraToolbar from './ui/CameraToolbar.jsx'
import HelpPanel from './ui/HelpPanel.jsx'
import styles from './ui/MapOverlay.module.css'

export default function App() {
  const controls = useRef(null)

  return (
    <main aria-label="3D 地图沙盘">
      <World controls={controls} />
      <header className={styles.header}>
        <h1><MountainSnow size={32} />SAND</h1>
        <span>雾岬群岛</span>
        <HelpPanel />
      </header>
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
