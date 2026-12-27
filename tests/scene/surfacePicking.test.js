import test from 'node:test'
import assert from 'node:assert/strict'
import { Mesh, OrthographicCamera, PlaneGeometry, Vector3 } from 'three'
import { createTerrain } from '../../src/scene/terrain.js'
import { pickSurface, uvToCanvas } from '../../src/scene/surfacePicking.js'

const terrain = new Mesh(createTerrain())
const rect = { left: 0, top: 0, width: 1600, height: 2000 }
const overhead = makeCamera(rect, [0, 18, 0], 100, [1, 0, 0])

function makeCamera({ width, height }, position, zoom, up = [0, 1, 0]) {
  const camera = new OrthographicCamera(-width / 2, width / 2, height / 2, -height / 2)
  camera.position.set(...position)
  camera.up.set(...up)
  camera.lookAt(0, 0, 0)
  camera.zoom = zoom
  camera.updateProjectionMatrix()
  return camera
}

function pickFromAbove(x, z) {
  // 让 +X 朝屏幕上方，俯视旋转矩阵能精确对齐三轴，避免角点因舍入落在网格外。
  const pointer = {
    clientX: rect.width / 2 + z * overhead.zoom,
    clientY: rect.height / 2 - x * overhead.zoom,
  }
  return pickSurface(pointer, rect, overhead, terrain)
}

function assertNear(actual, expected) {
  assert.equal(actual.length, expected.length)
  expected.forEach((value, i) => {
    assert.ok(Math.abs(actual[i] - value) <= 1e-5, `${actual[i]} 应接近 ${value}`)
  })
}

test('四角的世界坐标与底图 UV 一一对应', () => {
  for (const [x, z, u, v] of [
    [-8, -6, 0, 1], [8, -6, 1, 1], [-8, 6, 0, 0], [8, 6, 1, 0],
  ]) {
    const hit = pickFromAbove(x, z)
    assertNear(hit.position, [x, 0, z])
    assertNear(hit.uv, [u, v])
  }
})

test('共享顶点只返回一个地表位置，每次拾取的数据独立', () => {
  const hit = pickFromAbove(0, 0)
  const next = pickFromAbove(0, 0)
  assertNear(hit.position, [0, 0.615138, 0])
  assertNear(hit.uv, [0.5, 0.5])
  assert.notEqual(hit.position, next.position)
  assert.notEqual(hit.uv, next.uv)
})

test('画布坐标只翻转 V，保留小数和右下边界', () => {
  const hit = pickFromAbove(-4, -3)
  assertNear(hit.position, [-4, 0.213551, -3])
  assertNear(hit.uv, [0.25, 0.75])
  assertNear(uvToCanvas(hit.uv, 2048, 1536), [512, 384])
  assert.deepEqual(uvToCanvas([0.5, 0.5], 101, 51), [50.5, 25.5])
  assert.deepEqual(uvToCanvas([1, 0], 2048, 1536), [2048, 1536])
})

test('海面可以命中，超出地图不沿用上次命中', () => {
  assertNear(pickFromAbove(7.9, 5.99).position, [7.9, 0, 5.99])
  assert.equal(pickFromAbove(8.01, 0), null)
})

test('斜视穿过多处山坡时，位置和 UV 均来自最近的交点', () => {
  const view = { left: 0, top: 0, width: 1500, height: 950 }
  const camera = makeCamera(view, [1, 12, 13], 100)
  const hit = pickSurface({ clientX: 1125, clientY: 418 }, view, camera, terrain)
  assertNear(hit.position, [3.778149, 1.245005, 0.221921])
  assertNear(hit.uv, [0.736134, 0.481507])
})

test('改变视角、缩放和画布尺寸与偏移后，回投仍命中同一坡面点', () => {
  const source = pickFromAbove(-3.99, -2.98)
  for (const [position, zoom, width, height] of [
    [[1, 12, 13], 100, 1500, 950],
    [[-9, 15, 4], 92, 1440, 960],
  ]) {
    const view = { left: 55, top: 114, width, height }
    const camera = makeCamera(view, position, zoom)
    camera.updateMatrixWorld()
    const point = new Vector3(...source.position).project(camera)
    const hit = pickSurface({
      clientX: view.left + (1 + point.x) * width / 2,
      clientY: view.top + (1 - point.y) * height / 2,
    }, view, camera, terrain)
    assertNear(hit.position, source.position)
    assertNear(hit.uv, source.uv)
  }
})

test('画布外、空画布或地形未就绪时返回 null', () => {
  const camera = makeCamera(rect, [0, 18, 0], 200, [1, 0, 0])
  const center = { clientX: 800, clientY: 1000 }
  assert.equal(pickSurface({ ...center, clientX: -1 }, rect, camera, terrain), null)
  assert.equal(pickSurface({ ...center, clientY: 2001 }, rect, camera, terrain), null)
  assert.equal(pickSurface(center, { ...rect, width: 0 }, camera, terrain), null)
  assert.equal(pickSurface(center, { ...rect, height: 0 }, camera, terrain), null)
  assert.equal(pickSurface(center, rect, camera, null), null)
})

test('更新地形变换并忽略子网格，缺少 UV 时不返回位置', () => {
  const mesh = new Mesh(new PlaneGeometry(2, 2).rotateX(-Math.PI / 2))
  mesh.add(new Mesh(mesh.geometry.clone().translate(0, 4, 0)))
  mesh.position.y = 2
  const center = { clientX: 800, clientY: 1000 }
  assertNear(pickSurface(center, rect, overhead, mesh).position, [0, 2, 0])
  mesh.geometry.deleteAttribute('uv')
  assert.equal(pickSurface(center, rect, overhead, mesh), null)
})
