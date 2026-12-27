import { useEffectEvent, useLayoutEffect, useMemo, useRef } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { MapControls } from 'three/addons/controls/MapControls.js'
import { bindSurfaceEvents } from './surfaceEvents.js'
import { createTerrain, ocean } from './terrain.js'

function CameraControls({ controls, terrainMesh, onSurfaceClick, onSurfaceHover }) {
  const { camera, gl, size, invalidate } = useThree()
  const click = useEffectEvent(hit => onSurfaceClick?.(hit))
  const hover = useEffectEvent(hit => onSurfaceHover?.(hit))
  const needsClick = Boolean(onSurfaceClick)
  const needsHover = Boolean(onSurfaceHover)

  useLayoutEffect(() => {
    const zoom = Math.min(size.width / 15, size.height / 9.5)
    camera.position.set(1, 12, 13)
    camera.zoom = zoom
    camera.updateProjectionMatrix()

    const map = new MapControls(camera, gl.domElement)
    map.minZoom = zoom * 0.65
    map.maxZoom = zoom * 6
    map.maxPolarAngle = Math.PI * 0.43
    map.maxTargetRadius = 6
    map.addEventListener('change', invalidate)
    controls.current = map
    invalidate()
    return () => {
      map.removeEventListener('change', invalidate)
      map.dispose()
      controls.current = null
    }
  }, [camera, gl, size.width, size.height, invalidate, controls])

  useLayoutEffect(() => {
    if (!needsClick && !needsHover) return
    return bindSurfaceEvents(controls.current, terrainMesh.current, {
      onClick: needsClick && click,
      onHover: needsHover && hover,
    })
  }, [camera, gl, size.width, size.height, invalidate, controls, terrainMesh, needsClick, needsHover])

  return null
}

export default function World({ controls, onSurfaceClick, onSurfaceHover }) {
  const terrain = useMemo(createTerrain, [])
  const terrainMesh = useRef(null)

  return (
    <Canvas orthographic flat frameloop="demand" dpr={[1, 2]}>
      <color attach="background" args={[ocean]} />
      <ambientLight intensity={1.1} />
      <directionalLight position={[-6, 5, -3]} intensity={3.42} />
      <mesh ref={terrainMesh} geometry={terrain}>
        <meshLambertMaterial vertexColors flatShading />
      </mesh>
      <gridHelper args={[100, 100, '#b6e6e5', '#b6e6e5']} position-y={0.002}
        material-transparent material-opacity={0.065} />
      <CameraControls controls={controls} terrainMesh={terrainMesh}
        onSurfaceClick={onSurfaceClick} onSurfaceHover={onSurfaceHover} />
    </Canvas>
  )
}
