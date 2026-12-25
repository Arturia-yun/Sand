import { Color, Float32BufferAttribute, PlaneGeometry } from 'three'
import { ImprovedNoise } from 'three/addons/math/ImprovedNoise.js'

export const ocean = '#0d2a39'
const noise = new ImprovedNoise()
const palette = [
  [-0.26, ocean], [-0.14, '#126071'], [-0.04, '#44b5ac'], [0, '#a4e5c9'],
  [0.03, '#f6d89b'], [0.09, '#ddc383'], [0.18, '#98b66b'], [0.4, '#498261'],
  [0.68, '#326456'], [0.98, '#747965'], [1.23, '#a49b83'], [1.5, '#f9f6e9'],
].map(([level, hex]) => [level, new Color(hex)])

// 固定的山脊和海湾；噪声仅用于细化这张示例地图，不接受随机种子。
const ridge = (dx, dz) => Math.exp(-dx * dx - dz * dz)

function elevation(x, z) {
  let h = 1.6 * ridge((x + 1) / 3.6, (z + 0.35 * x + 0.6) / 2.1)
    + 1.2 * ridge((x - 3.6) / 1.7, (z - 1) / 2.3)
    + 0.98 * ridge((x + 4.5) / 1.2, (z + 2.7) / 1.4)
    + 0.92 * ridge((x + 2.4) / 1.1, (z - 3.1) / 0.85)
    + 0.84 * ridge((x - 3.8) / 1.15, (z + 3.1) / 0.8) - 0.62
  for (let f = 0.6; f < 24; f *= 2) {
    h += 0.42 / f ** 0.8 * noise.noise(x * f, z * f, 4.7)
  }
  return h - Math.max(0, Math.abs(x) - 6.5, Math.abs(z) - 4.8)
}

export function createTerrain() {
  const geometry = new PlaneGeometry(16, 12, 400, 300).rotateX(-Math.PI / 2)
  const { position } = geometry.attributes
  const colors = new Float32BufferAttribute(new Float32Array(position.count * 3), 3)
  const color = new Color()
  for (let i = 0; i < position.count; i++) {
    const height = elevation(position.getX(i), position.getZ(i))
    const h = height > 0 ? height * 1.55 : height
    position.setY(i, Math.max(0, h))
    const high = palette.findIndex(([level]) => level >= h)
    if (high <= 0) {
      color.copy(h > 0 ? palette.at(-1)[1] : palette[0][1])
    } else {
      const [start, from] = palette[high - 1]
      const [end, to] = palette[high]
      color.lerpColors(from, to, (h - start) / (end - start))
    }
    colors.setXYZ(i, color.r, color.g, color.b)
  }
  geometry.setAttribute('color', colors)
  geometry.computeVertexNormals()
  return geometry
}
