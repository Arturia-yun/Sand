import { useRef } from 'react'
import { motion } from 'motion/react'
import { CircleHelp, Focus, Map, Minus, MountainSnow, Plus } from 'lucide-react'
import World from './scene/World.jsx'

export default function App() {
  const controls = useRef(null)

  return (
    <main aria-label="3D 地图沙盘">
      <World controls={controls} />
      <header>
        <h1><MountainSnow size={32} />SAND</h1>
        <span>雾岬群岛</span>
        <motion.button popoverTarget="guide" whileTap={{ scale: 0.94 }}>
          <CircleHelp /> 操作指南
        </motion.button>
        <aside popover="auto" id="guide">
          <p>平移地图 <span>左键拖动</span></p>
          <p>旋转与倾斜 <span>右键拖动</span></p>
          <p>缩放地图 <span>滚动滚轮</span></p>
        </aside>
      </header>
      <motion.div className="toolbar" role="group" aria-label="地图视角"
        initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
        <motion.button aria-label="缩小" whileTap={{ scale: 0.88 }}
          onClick={() => controls.current?.dollyOut(0.8)}><Minus /></motion.button>
        <motion.button aria-label="放大" whileTap={{ scale: 0.88 }}
          onClick={() => controls.current?.dollyIn(0.8)}><Plus /></motion.button>
        <motion.button whileTap={{ scale: 0.94 }} onClick={() => {
          const map = controls.current
          map?.rotateUp(map.getPolarAngle())
        }}><Map /> 俯视</motion.button>
        <motion.button className="reset" whileTap={{ scale: 0.94 }}
          onClick={() => controls.current?.reset()}><Focus /> 回到全图</motion.button>
      </motion.div>
    </main>
  )
}
