import { useEffect, useEffectEvent, useLayoutEffect, useRef } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { MapControls } from 'three/addons/controls/MapControls.js'
import { bindSurfaceEvents } from './surfaceEvents.js'
import { kmPerUnit } from './maps.js'
import { ocean } from './terrain.js'

function CameraControls({ controls, terrainMesh, preset, onZoom, onSurfaceClick, onSurfaceHover }) {
  const { camera, gl, size, invalidate } = useThree()
  const click = useEffectEvent(hit => onSurfaceClick?.(hit))
  const hover = useEffectEvent(hit => onSurfaceHover?.(hit))
  const needsClick = Boolean(onSurfaceClick)
  const needsHover = Boolean(onSurfaceHover)

  useLayoutEffect(() => {
    const width = preset.widthKm / kmPerUnit
    const depth = preset.depthKm / kmPerUnit
    const zoom = Math.min(size.width / width, size.height / depth) / 1.05
    camera.position.set(0, width, width * 0.85)
    camera.zoom = zoom
    camera.updateProjectionMatrix()

    const map = new MapControls(camera, gl.domElement)
    map.minZoom = zoom * 0.65
    map.maxZoom = zoom * 6
    map.maxPolarAngle = Math.PI * 0.43
    map.maxTargetRadius = Math.hypot(width, depth) / 2
    function update() {
      onZoom(camera.zoom)
      invalidate()
    }
    map.addEventListener('change', update)
    controls.current = map
    update()
    return () => {
      map.removeEventListener('change', update)
      map.dispose()
      controls.current = null
    }
  }, [camera, gl, size.width, size.height, invalidate, controls, preset, onZoom])

  useLayoutEffect(() => {
    if (!needsClick && !needsHover) return
    return bindSurfaceEvents(controls.current, terrainMesh.current, {
      onClick: needsClick && click,
      onHover: needsHover && hover,
    })
  }, [camera, gl, size.width, size.height, invalidate, controls, preset, onZoom, terrainMesh, needsClick, needsHover])

  return null
}

export default function World({ controls, surface, onZoom, onSurfaceClick, onSurfaceHover }) {
  const { preset, geometry, texture } = surface
  const terrainMesh = useRef(null)
  useEffect(() => () => {
    geometry.dispose()
    texture?.dispose()
  }, [geometry, texture])

  return (
    <Canvas orthographic flat frameloop="demand" dpr={[1, 2]}>
      <color attach="background" args={[ocean]} />
      <ambientLight intensity={1.1} />
      <directionalLight position={[-6, 5, -3]} intensity={3.42} />
      <mesh ref={terrainMesh} geometry={geometry}>
        <meshLambertMaterial key={preset.id} map={texture ?? null} vertexColors={!texture} flatShading={!texture} />
      </mesh>
      <gridHelper args={[100, 100, '#b6e6e5', '#b6e6e5']} position-y={0.002}
        material-transparent material-opacity={0.065} />
      <CameraControls controls={controls} terrainMesh={terrainMesh} preset={preset} onZoom={onZoom}
        onSurfaceClick={onSurfaceClick} onSurfaceHover={onSurfaceHover} />
    </Canvas>
  )
}
