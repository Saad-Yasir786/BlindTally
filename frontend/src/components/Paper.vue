<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { ptr, calm, fine, rosette } from '../fx'

const a = rosette(1290, 170, 190, 26, 18, 13, 11, 0.22)
const b = rosette(150, 900, 150, 20, 14, 11, 10, 0.3)
const cv = ref(null)
const lens = ref(null)
const inner = ref(null)
const uv = ref(false)
const inks = ['rgba(106,44,158,0.55)', 'rgba(36,52,111,0.5)', 'rgba(163,38,58,0.45)', 'rgba(31,107,74,0.4)']
let ctx = null
let raf = 0
let fs = []
let w = 0
let h = 0
let lx = 0
let ly = 0
let last = 0
let slow = 0
let moving = true

function size() {
  const d = Math.min(devicePixelRatio || 1, 1.5)
  w = innerWidth
  h = innerHeight
  cv.value.width = w * d
  cv.value.height = h * d
  ctx.setTransform(d, 0, 0, d, 0, 0)
  ctx.lineCap = 'round'
  ctx.lineWidth = 1
}

function seed() {
  const n = w < 700 ? 26 : 64
  fs = Array.from({ length: n }, () => ({
    x: Math.random() * w,
    y: Math.random() * h,
    a: Math.random() * Math.PI * 2,
    l: 7 + Math.random() * 9,
    c: (Math.random() - 0.5) * 7,
    vx: (Math.random() - 0.5) * 0.05,
    vy: (Math.random() - 0.5) * 0.05,
    va: (Math.random() - 0.5) * 0.002,
    s: inks[(Math.random() * inks.length) | 0]
  }))
}

function draw() {
  ctx.clearRect(0, 0, w, h)
  for (const f of fs) {
    const dx = Math.cos(f.a) * f.l * 0.5
    const dy = Math.sin(f.a) * f.l * 0.5
    ctx.strokeStyle = f.s
    ctx.beginPath()
    ctx.moveTo(f.x - dx, f.y - dy)
    ctx.quadraticCurveTo(f.x - dy * f.c * 0.2, f.y + dx * f.c * 0.2, f.x + dx, f.y + dy)
    ctx.stroke()
  }
}

function frame(t) {
  const dt = Math.min(48, t - (last || t))
  last = t
  slow = dt > 24 ? slow + 1 : Math.max(0, slow - 1)
  if (slow > 90 && fs.length > 12) {
    fs.length = fs.length >> 1
    slow = 0
  }
  const k = dt / 16.7
  const mx = ptr.x * w
  const my = ptr.y * h
  for (const f of fs) {
    if (ptr.on) {
      const dx = f.x - mx
      const dy = f.y - my
      const d2 = dx * dx + dy * dy
      if (d2 < 12100 && d2 > 1) {
        const d = Math.sqrt(d2)
        const p = (1 - d / 110) * k
        f.x += (dx / d) * p * 1.1
        f.y += (dy / d) * p * 1.1
        f.a += p * 0.05
      }
    }
    f.x += f.vx * k
    f.y += f.vy * k
    f.a += f.va * k
    if (f.x < -10) f.x = w + 10
    else if (f.x > w + 10) f.x = -10
    if (f.y < -10) f.y = h + 10
    else if (f.y > h + 10) f.y = -10
  }
  draw()
  if (uv.value) {
    lx += (mx - lx) * 0.22
    ly += (my - ly) * 0.22
    lens.value.style.transform = `translate3d(${(lx - 170) | 0}px,${(ly - 170) | 0}px,0)`
    inner.value.style.transform = `translate3d(${(170 - lx) | 0}px,${(170 - ly) | 0}px,0)`
  }
  uv.value = fine() && ptr.on
  raf = requestAnimationFrame(frame)
}

function go() {
  if (!raf && moving) {
    last = 0
    raf = requestAnimationFrame(frame)
  }
}

function stop() {
  cancelAnimationFrame(raf)
  raf = 0
}

function vis() {
  document.hidden ? stop() : go()
}

function fit() {
  size()
  seed()
  if (!moving) draw()
}

onMounted(() => {
  ctx = cv.value.getContext('2d')
  moving = !calm()
  fit()
  addEventListener('resize', fit, { passive: true })
  document.addEventListener('visibilitychange', vis)
  go()
})

onBeforeUnmount(() => {
  stop()
  removeEventListener('resize', fit)
  document.removeEventListener('visibilitychange', vis)
})
</script>

<template>
  <div class="pp" aria-hidden="true">
    <svg class="pp-gl" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">
      <path :d="a" />
      <path :d="b" />
    </svg>
    <canvas ref="cv" class="pp-fb"></canvas>
    <div ref="lens" class="pp-uv" :class="{ on: uv }">
      <div ref="inner" class="pp-in">
        <svg class="pp-gl uvl" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">
          <defs>
            <pattern id="mt" width="168" height="22" patternUnits="userSpaceOnUse">
              <text x="0" y="14" class="mt">BLINDTALLY SEALED BALLOT</text>
            </pattern>
          </defs>
          <rect width="1600" height="1000" fill="url(#mt)" />
          <path :d="a" />
          <path :d="b" />
        </svg>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pp {
  position: fixed;
  inset: 0;
  z-index: 0;
  overflow: hidden;
  pointer-events: none;
  background: radial-gradient(120% 80% at 12% -10%, #f6f8f3 0%, transparent 55%), linear-gradient(180deg, #eef1eb 0%, #e7ece5 100%);
}

.pp-gl {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.pp-gl path {
  fill: none;
  stroke: rgba(36, 52, 111, 0.13);
  stroke-width: 0.6;
}

.pp-fb {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.pp-uv {
  position: absolute;
  left: 0;
  top: 0;
  width: 340px;
  height: 340px;
  border-radius: 50%;
  overflow: hidden;
  opacity: 0;
  transition: opacity 0.4s var(--ease);
  -webkit-mask-image: radial-gradient(circle, #000 40%, transparent 70%);
  mask-image: radial-gradient(circle, #000 40%, transparent 70%);
  background: rgba(40, 20, 80, 0.05);
  will-change: transform;
}

.pp-uv.on {
  opacity: 1;
}

.pp-in {
  position: absolute;
  left: 0;
  top: 0;
  width: 100vw;
  height: 100vh;
  will-change: transform;
}

.uvl path {
  stroke: rgba(123, 52, 255, 0.4);
  stroke-width: 0.6;
}

.mt {
  font-family: var(--mono);
  font-size: 9px;
  fill: rgba(16, 150, 142, 0.42);
}
</style>
