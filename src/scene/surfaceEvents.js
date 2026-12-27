import { pickSurface } from './surfacePicking.js'

function isPlainLeft(event) {
  return event.pointerType === 'mouse' && event.isPrimary && event.button === 0
    && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey
}

function withinClick(start, event) {
  return start.pointerId === event.pointerId
    && Math.hypot(event.clientX - start.clientX, event.clientY - start.clientY) < 4
}

export function bindSurfaceEvents(map, terrainMesh, { onClick, onHover }) {
  const canvas = map.domElement
  const doc = canvas.ownerDocument
  const win = doc.defaultView
  const controller = new AbortController()
  const options = { signal: controller.signal, passive: true }
  let press = null
  let frame = null
  let latestMove = null
  let hovering = false

  function pick(event) {
    return pickSurface(event, canvas.getBoundingClientRect(), map.object, terrainMesh)
  }

  function cancel() {
    press = null
    if (frame !== null) win.cancelAnimationFrame(frame)
    frame = null
    latestMove = null
    if (hovering) onHover(null)
    hovering = false
  }

  function pointerDown(event) {
    cancel()
    if (onClick && isPlainLeft(event) && event.buttons === 1 && pick(event)) press = event
  }

  function pointerMove(event) {
    if (press && (event.buttons !== 1 || !withinClick(press, event))) press = null
    if (!onHover || event.buttons || event.pointerType !== 'mouse') return
    latestMove = event
    if (frame !== null) return
    frame = win.requestAnimationFrame(() => {
      frame = null
      const hit = pick(latestMove)
      latestMove = null
      hovering = Boolean(hit)
      onHover(hit)
    })
  }

  function pointerUp(event) {
    const start = press
    press = null
    if (!start || !isPlainLeft(event) || !withinClick(start, event)) return
    // MapControls 捕获了指针，松开时的事件目标可能仍是画布。
    if (doc.elementFromPoint(event.clientX, event.clientY) !== canvas) return
    const hit = pick(event)
    if (hit) onClick(hit)
  }

  canvas.addEventListener('pointerdown', pointerDown, options)
  canvas.addEventListener('pointermove', pointerMove, options)
  canvas.addEventListener('pointerup', pointerUp, options)
  for (const type of ['pointercancel', 'lostpointercapture', 'pointerleave', 'wheel']) {
    canvas.addEventListener(type, cancel, options)
  }
  win.addEventListener('blur', cancel, options)
  map.addEventListener('change', cancel)

  return () => {
    controller.abort()
    map.removeEventListener('change', cancel)
    cancel()
  }
}
