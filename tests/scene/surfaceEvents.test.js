import test from 'node:test'
import assert from 'node:assert/strict'
import { EventDispatcher, Mesh, OrthographicCamera, PlaneGeometry } from 'three'
import { bindSurfaceEvents } from '../../src/scene/surfaceEvents.js'

function setup(t, { click = true, hover = true } = {}) {
  const canvas = new EventTarget()
  const win = new EventTarget()
  const frames = new Set()
  win.requestAnimationFrame = callback => {
    frames.add(callback)
    return callback
  }
  win.cancelAnimationFrame = callback => frames.delete(callback)
  canvas.ownerDocument = { defaultView: win, elementFromPoint: () => canvas }
  canvas.getBoundingClientRect = () => ({ left: 0, top: 0, width: 100, height: 100 })
  const map = new EventDispatcher()
  map.domElement = canvas
  map.object = new OrthographicCamera(-1, 1, 1, -1)
  map.object.position.z = 3
  const mesh = new Mesh(new PlaneGeometry(1, 1))
  const raycast = t.mock.method(mesh, 'raycast')
  const clicks = []
  const hovers = []
  const dispose = bindSurfaceEvents(map, mesh, {
    onClick: click && (hit => clicks.push(hit)),
    onHover: hover && (hit => hovers.push(hit)),
  })
  t.after(dispose)

  function send(type, props) {
    canvas.dispatchEvent(Object.assign(new Event(type), {
      clientX: 50, clientY: 50, pointerId: 1, pointerType: 'mouse', isPrimary: true,
      button: 0, buttons: type === 'pointerdown' ? 1 : 0, ...props,
    }))
  }

  function flush() {
    for (const callback of frames) callback()
    frames.clear()
  }

  return { send, canvas, win, map, clicks, hovers, raycast, flush, dispose }
}

test('普通左键只确认一次，使用松开位置，控件 start 不取消单击', t => {
  const { send, map, clicks } = setup(t)
  send('pointerdown')
  map.dispatchEvent({ type: 'start' })
  send('pointerup', { clientX: 53 })
  send('pointerup')
  assert.equal(clicks.length, 1)
  assert.ok(Math.abs(clicks[0].position[0] - 0.06) < 1e-5)
})

test('非主鼠标、其他按键及组合键不触发拾取', t => {
  const { send, clicks, raycast } = setup(t)
  for (const props of [
    { pointerType: 'touch' }, { pointerType: 'pen' }, { isPrimary: false },
    { button: 1 }, { button: 2 }, { buttons: 3 },
    { ctrlKey: true }, { metaKey: true }, { shiftKey: true }, { altKey: true },
  ]) {
    send('pointerdown', props)
    send('pointerup')
  }
  assert.equal(clicks.length, 0)
  assert.equal(raycast.mock.callCount(), 0)
})

test('拖回起点、松开时达到距离阈值、指针不同或任一端未命中都不确认', t => {
  const { send, clicks, canvas } = setup(t)
  send('pointerdown')
  send('pointermove', { clientX: 54, buttons: 1 })
  send('pointerup')
  send('pointerdown')
  send('pointerup', { clientX: 53, clientY: 53 })
  send('pointerdown')
  send('pointerup', { pointerId: 2 })
  send('pointerdown', { clientX: 24 })
  send('pointerup', { clientX: 26 })
  send('pointerdown', { clientX: 26 })
  send('pointerup', { clientX: 24 })
  send('pointerdown')
  canvas.ownerDocument.elementFromPoint = () => new EventTarget()
  send('pointerup')
  assert.equal(clicks.length, 0)
})

test('镜头变化、滚轮、失焦和指针中断取消当次单击，下一次仍可用', t => {
  const { send, win, map, clicks } = setup(t)
  for (const cancel of [
    () => map.dispatchEvent({ type: 'change' }),
    () => win.dispatchEvent(new Event('blur')),
    () => send('wheel'),
    () => send('pointercancel'),
    () => send('lostpointercapture'),
    () => send('pointerleave'),
  ]) {
    send('pointerdown')
    cancel()
    send('pointerup')
  }
  assert.equal(clicks.length, 0)
  send('pointerdown')
  send('pointerup')
  assert.equal(clicks.length, 1)
})

test('仅悬停时每帧只拾取最后位置，未命中和离开时清空预览', t => {
  const { send, flush, hovers, raycast } = setup(t, { click: false })
  send('pointerdown')
  send('pointermove', { buttons: 1 })
  send('pointerup')
  send('pointermove', { clientX: 10 })
  send('pointermove')
  assert.equal(raycast.mock.callCount(), 0)
  flush()
  assert.equal(raycast.mock.callCount(), 1)
  assert.deepEqual(hovers[0].uv, [0.5, 0.5])
  send('pointermove', { clientX: 10 })
  flush()
  assert.equal(hovers[1], null)
  send('pointermove')
  flush()
  send('pointermove')
  send('pointerleave')
  flush()
  assert.equal(hovers.length, 4)
  assert.equal(hovers[3], null)
})

test('仅单击时移动不拾取，移除监听后不再响应', t => {
  const { send, flush, raycast, dispose, clicks } = setup(t, { hover: false })
  send('pointermove')
  flush()
  assert.equal(raycast.mock.callCount(), 0)
  send('pointerdown')
  dispose()
  send('pointerup')
  send('pointerdown')
  send('pointerup')
  assert.equal(raycast.mock.callCount(), 1)
  assert.equal(clicks.length, 0)
})

test('镜头变化和卸载会取消待处理的悬停，不会再显示旧预览', t => {
  const { send, map, flush, hovers, raycast, dispose } = setup(t)
  send('pointermove')
  flush()
  send('pointermove')
  map.dispatchEvent({ type: 'change' })
  flush()
  send('pointermove')
  dispose()
  flush()
  assert.equal(raycast.mock.callCount(), 1)
  assert.equal(hovers.length, 2)
  assert.equal(hovers[1], null)
})
