<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { auth } from '../auth'

function wave(b, a, p, close = true) {
  let d = `M0 ${b} Q${p / 4} ${b - a} ${p / 2} ${b}`
  for (let x = p; x <= 2880; x += p / 2) d += ` T${x} ${b}`
  return close ? d + ' L2880 240 L0 240Z' : d
}

const fills = [
  { k: 'f1', d: wave(70, 30, 1440), f: 'url(#fg1)' },
  { k: 'f2', d: wave(118, 24, 720), f: 'url(#fg2)' },
  { k: 'f3', d: wave(170, 16, 480), f: '#151c3d' }
]

const lines = Array.from({ length: 7 }, (_, i) => wave(176 + i * 9, 12 - i, 480, false))

const el = ref(null)
const live = ref(false)
let io = null

onMounted(() => {
  io = new IntersectionObserver(([e]) => (live.value = e.isIntersecting))
  io.observe(el.value)
})

onBeforeUnmount(() => io?.disconnect())
</script>

<template>
  <footer ref="el" class="ft" :class="{ live }">
    <div class="ft-w" aria-hidden="true">
      <svg class="ft-s defs" width="0" height="0">
        <defs>
          <linearGradient id="fg1" gradientUnits="userSpaceOnUse" x1="0" x2="1440" y1="0" y2="0" spreadMethod="repeat">
            <stop offset="0" stop-color="#cdbfe0" />
            <stop offset="0.5" stop-color="#b9c6e4" />
            <stop offset="1" stop-color="#cdbfe0" />
          </linearGradient>
          <linearGradient id="fg2" gradientUnits="userSpaceOnUse" x1="0" x2="1440" y1="0" y2="0" spreadMethod="repeat">
            <stop offset="0" stop-color="#6a2c9e" />
            <stop offset="0.45" stop-color="#3b3a8f" />
            <stop offset="0.75" stop-color="#24346f" />
            <stop offset="1" stop-color="#6a2c9e" />
          </linearGradient>
        </defs>
      </svg>
      <svg v-for="l in fills" :key="l.k" class="ft-s" :class="l.k" viewBox="0 0 2880 240" preserveAspectRatio="none">
        <path :d="l.d" :fill="l.f" />
      </svg>
      <svg class="ft-s f3 ln" viewBox="0 0 2880 240" preserveAspectRatio="none">
        <path v-for="(d, i) in lines" :key="i" :d="d" />
      </svg>
    </div>
    <div class="ft-b">
      <div class="wrap ft-in">
        <div class="ft-id">
          <RouterLink to="/" class="ft-br">BlindTally</RouterLink>
          <p>Campus elections where your choice is encrypted and kept apart from your name.</p>
        </div>
        <nav class="ft-nav" aria-label="Footer">
          <div class="ft-col">
            <h2 class="ft-h">Vote</h2>
            <RouterLink to="/elections">Elections</RouterLink>
            <template v-if="!auth.user">
              <RouterLink to="/register">Register</RouterLink>
              <RouterLink to="/login">Sign in</RouterLink>
            </template>
            <RouterLink v-else to="/password">Change password</RouterLink>
          </div>
          <div class="ft-col">
            <h2 class="ft-h">Project</h2>
            <RouterLink to="/status">Server status</RouterLink>
            <a href="https://github.com/Saad-Yasir786/BlindTally" target="_blank" rel="noopener noreferrer">Source code</a>
          </div>
        </nav>
      </div>
      <div class="wrap">
        <div class="ft-end">
          <span>Saad Yasir and Ahmed Rana</span>
          <span>Data Communication and Computer Networks Lab, Project 01</span>
        </div>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.ft {
  position: relative;
  z-index: 1;
  margin-top: 40px;
  color: #eef0f6;
}

.ft-w {
  position: relative;
  height: clamp(110px, 13vw, 200px);
  overflow: hidden;
}

.defs {
  position: absolute;
}

.ft-s {
  position: absolute;
  left: 0;
  bottom: -1px;
  width: 200%;
  height: 100%;
  will-change: transform;
}

.f1 {
  animation: wv 70s linear infinite;
}

.f2 {
  animation: wv 46s linear infinite reverse;
}

.f3 {
  animation: wv 90s linear infinite;
}

.ln path {
  fill: none;
  stroke: rgba(238, 240, 246, 0.16);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

.ft:not(.live) .ft-s {
  animation-play-state: paused;
}

.ft-b {
  background: linear-gradient(180deg, #151c3d 0%, #10152e 100%);
  padding: 16px 0 36px;
}

.ft-in {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 48px;
  padding-bottom: 48px;
}

.ft-id {
  max-width: 360px;
}

.ft-br {
  font-stretch: 122%;
  font-weight: 780;
  font-size: 30px;
  letter-spacing: -0.03em;
}

.ft-id p {
  margin-top: 12px;
  color: #c3c8dc;
}

.ft-nav {
  display: flex;
  gap: 72px;
}

.ft-col {
  display: grid;
  align-content: start;
  gap: 10px;
}

.ft-h {
  font-size: 14px;
  font-stretch: 100%;
  font-weight: 600;
  letter-spacing: 0;
  color: #b99ce0;
  margin-bottom: 4px;
}

.ft-col a {
  width: fit-content;
  color: #f4f5fa;
  background: linear-gradient(currentColor, currentColor) 0 100% / 0 1px no-repeat;
  transition: background-size 0.3s var(--ease);
}

.ft-col a:hover {
  background-size: 100% 1px;
}

.ft-end {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 12px;
  padding-top: 22px;
  border-top: 1px solid rgba(238, 240, 246, 0.14);
  font-size: 14px;
  color: #a9aec6;
}

@keyframes wv {
  to {
    transform: translate3d(-50%, 0, 0);
  }
}

@media (max-width: 560px) {
  .ft-nav {
    gap: 48px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .ft-s {
    animation: none;
  }
}
</style>
