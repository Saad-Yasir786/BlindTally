export const ptr = { x: 0.5, y: 0.35, on: false }

export const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches
export const fine = () => matchMedia('(pointer: fine)').matches

let wired = false

export function wire() {
  if (wired) return
  wired = true
  addEventListener(
    'pointermove',
    (e) => {
      if (e.pointerType !== 'mouse') return
      ptr.x = e.clientX / innerWidth
      ptr.y = e.clientY / innerHeight
      ptr.on = true
    },
    { passive: true }
  )
  addEventListener('mouseout', (e) => {
    if (!e.relatedTarget) ptr.on = false
  })
}

export function rosette(cx, cy, r, amp, lobes, rings, step, turn) {
  let d = ''
  const n = 540
  for (let k = 0; k < rings; k++) {
    const rr = r + k * step
    const ph = k * turn
    for (let i = 0; i <= n; i++) {
      const t = (i / n) * Math.PI * 2
      const q = rr + amp * Math.sin(lobes * t + ph) + amp * 0.35 * Math.sin(lobes * 3 * t - ph)
      const x = cx + q * Math.cos(t)
      const y = cy + q * Math.sin(t)
      d += (i ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1)
    }
  }
  return d
}
