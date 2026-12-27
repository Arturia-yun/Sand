import test from 'node:test'
import assert from 'node:assert/strict'
import { createTerrain } from '../../src/scene/terrain.js'

test('预设地形包含海面和山峰，地图边缘均为深海', () => {
  const terrain = createTerrain()
  terrain.computeBoundingBox()
  const { min, max } = terrain.boundingBox
  assert.equal(min.y, 0)
  assert.ok(max.y > 1)

  const { position, color } = terrain.attributes
  assert.equal(color.count, position.count)
  const sea = color.array.slice(0, 3)
  for (let i = 0; i < position.count; i++) {
    if (Math.abs(position.getX(i)) === max.x || Math.abs(position.getZ(i)) === max.z) {
      assert.deepEqual(color.array.subarray(i * 3, i * 3 + 3), sea)
    }
  }
})
