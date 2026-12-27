import { PlaneGeometry, SRGBColorSpace, Texture } from 'three'
import { createTerrain } from './terrain.js'

export const kmPerUnit = 50
export const maps = [
  { id: 'mist', name: '雾岬群岛', widthKm: 800, depthKm: 600 },
  { id: 'sengoku', name: '战国列岛', widthKm: 1800, depthKm: 1350, relief: 18 },
  { id: 'tokaido', name: '东海道', widthKm: 480, depthKm: 300, relief: 5 },
  { id: 'seto', name: '濑户内海', widthKm: 400, depthKm: 240, relief: 5 },
  { id: 'kanto', name: '关东平原', widthKm: 240, depthKm: 180, relief: 5 },
]

export function scaleBar(zoom) {
  const maxKm = 120 * kmPerUnit / zoom
  const unit = 10 ** Math.floor(Math.log10(maxKm))
  const km = [5, 2, 1].find(step => step * unit <= maxKm) * unit
  return { km, pixels: km * zoom / kmPerUnit }
}

export function heightGeometry({ widthKm, depthKm, relief }, { width, height, data }) {
  if (width < 2 || (width - 1) * depthKm !== (height - 1) * widthKm) {
    throw new Error('高度图尺寸不匹配')
  }
  const geometry = new PlaneGeometry(widthKm / kmPerUnit, depthKm / kmPerUnit, width - 1, height - 1)
  geometry.rotateX(-Math.PI / 2)
  const { position } = geometry.attributes
  // 高度图每级 16 米，首行对应北侧（-Z），海面为 0。
  for (let i = 0; i < position.count; i++) {
    position.setY(i, data[4 * i] * 0.016 * relief / kmPerUnit)
  }
  geometry.computeVertexNormals()
  return geometry
}

async function readImage(id, file) {
  const image = new Image()
  image.src = `/assets/maps/${id}/world-${file}`
  await image.decode()
  return image
}

export async function loadMap(preset) {
  if (preset.id === 'mist') return { preset, geometry: createTerrain() }
  const [heightMap, colorMap] = await Promise.all([
    readImage(preset.id, 'height.png'), readImage(preset.id, 'color.webp'),
  ])
  if (colorMap.width * preset.depthKm !== colorMap.height * preset.widthKm) {
    throw new Error('地表贴图尺寸不匹配')
  }
  const canvas = document.createElement('canvas')
  canvas.width = heightMap.width
  canvas.height = heightMap.height
  const context = canvas.getContext('2d')
  context.drawImage(heightMap, 0, 0)
  const geometry = heightGeometry(preset, context.getImageData(0, 0, canvas.width, canvas.height))
  const texture = new Texture(colorMap)
  texture.colorSpace = SRGBColorSpace
  texture.needsUpdate = true
  return { preset, geometry, texture }
}
