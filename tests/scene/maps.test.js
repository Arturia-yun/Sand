import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { Mesh, OrthographicCamera } from 'three'
import { heightGeometry, kmPerUnit, maps, scaleBar } from '../../src/scene/maps.js'
import { pickSurface } from '../../src/scene/surfacePicking.js'

test('四张战区地图的高度图与地图范围等比例，地表贴图随包提供', () => {
  for (const { id, widthKm, depthKm } of maps.slice(1)) {
    const dir = new URL(`../../public/assets/maps/${id}/`, import.meta.url)
    const png = readFileSync(new URL('world-height.png', dir))
    assert.equal(png.readUInt32BE(16), 401)
    assert.equal(png.readUInt32BE(20), 400 * depthKm / widthKm + 1)
    assert.equal(readFileSync(new URL('world-color.webp', dir)).toString('ascii', 8, 12), 'WEBP')
  }
})

test('高度图北侧的山峰、南侧海面与实际拾取坐标一致', () => {
  const preset = { widthKm: 200, depthKm: 150, relief: 5 }
  const data = new Uint8ClampedArray(5 * 4 * 4)
  data[(5 + 2) * 4] = 125
  const terrain = new Mesh(heightGeometry(preset, { width: 5, height: 4, data }))
  const camera = new OrthographicCamera(-2, 2, 1.5, -1.5)
  camera.position.set(0, 8, 0)
  camera.up.set(0, 0, -1)
  camera.lookAt(0, 0, 0)
  const rect = { left: 0, top: 0, width: 400, height: 300 }
  const pick = clientY => pickSurface({ clientX: 200, clientY }, rect, camera, terrain)
  const peak = pick(100)
  assert.ok(Math.abs(peak.position[1] - 0.2) < 1e-6)
  assert.ok(Math.abs(peak.uv[1] - 2 / 3) < 1e-6)
  assert.equal(pick(200).position[1], 0)
  assert.throws(() => heightGeometry(preset, { width: 5, height: 5, data }), /尺寸/)
})

test('缩放后比例尺长度仍对应水平公里数', () => {
  for (const zoom of [16, 60, 120, 480, 1200, 3200]) {
    const { km, pixels } = scaleBar(zoom)
    assert.ok(pixels >= 48 && pixels <= 120)
    assert.equal(pixels / zoom * kmPerUnit, km)
  }
})
