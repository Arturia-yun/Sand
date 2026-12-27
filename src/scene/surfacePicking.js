import { Raycaster } from 'three'

const raycaster = new Raycaster()

export function pickSurface({ clientX, clientY }, rect, camera, terrainMesh) {
  const { left, top, width, height } = rect
  if (!camera || !terrainMesh || width <= 0 || height <= 0) return null

  const s = (clientX - left) / width
  const t = (clientY - top) / height
  if (!(s >= 0 && s <= 1 && t >= 0 && t <= 1)) return null

  camera.updateWorldMatrix(true, false)
  terrainMesh.updateWorldMatrix(true, false)
  raycaster.setFromCamera({ x: 2 * s - 1, y: 1 - 2 * t }, camera)
  const [hit] = raycaster.intersectObject(terrainMesh, false)
  if (!hit?.uv) return null

  return { position: hit.point.toArray(), uv: hit.uv.toArray() }
}

export function uvToCanvas([u, v], width, height) {
  return [u * width, (1 - v) * height]
}
