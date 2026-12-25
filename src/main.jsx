import { createRoot } from 'react-dom/client'
import { Alert, MantineProvider } from '@mantine/core'
import { MotionConfig } from 'motion/react'
import WebGL from 'three/addons/capabilities/WebGL.js'
import '@mantine/core/styles.layer.css'
import './style.css'
import App from './App.jsx'
import { theme } from './ui/theme.js'

createRoot(document.getElementById('root')).render(
  <MantineProvider theme={theme} forceColorScheme="dark">
    <MotionConfig reducedMotion="user">
      {WebGL.isWebGL2Available() ? <App /> : (
        <Alert color="red" m="md" title="无法启动 3D 地图">请启用 WebGL 2 或更换浏览器。</Alert>
      )}
    </MotionConfig>
  </MantineProvider>,
)
