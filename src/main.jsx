import { createRoot } from 'react-dom/client'
import { MotionConfig } from 'motion/react'
import WebGL from 'three/addons/capabilities/WebGL.js'
import App from './App.jsx'
import './style.css'

createRoot(document.getElementById('root')).render(
  <MotionConfig reducedMotion="user">
    {WebGL.isWebGL2Available() ? <App /> : <p role="alert">无法启动 3D 地图，请启用 WebGL 2 或更换浏览器。</p>}
  </MotionConfig>,
)
