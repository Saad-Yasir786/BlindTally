<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { auth } from '../auth'
import { ptr, calm } from '../fx'

const steps = [
  { t: 'Mark your choice', p: 'Approved students pick one candidate per election. The server checks that the election is open and the candidate belongs to it.' },
  { t: 'Tear off the counterfoil', p: 'The record that you voted is stored on its own, with your account. That is how BlindTally stops anyone voting twice.' },
  { t: 'Fold it shut', p: 'Your choice is encrypted before it reaches the database. The ballot keeps no name and no time of voting.' },
  { t: 'Into the box until close', p: 'Nothing is counted while voting is open. When the admin closes the election, the ballots are opened and tallied.' }
]
const names = ['Ayesha Khan', 'Bilal Ahmed', 'Hira Siddiqui', 'Usman Tariq']
const centers = [0.06, 0.24, 0.44, 0.64, 0.86]

const sc = ref(null)
const cam = ref(null)
const stub = ref(null)
const body = ref(null)
const half = ref(null)
const mk = ref(null)
const copy = []
const idx = ref(0)
const k = ref(1)
const still = ref(false)
let raf = 0
let cur = 0
let rx = -12
let ry = -22

function cp(el, i) {
  if (el) copy[i] = el
}

function clamp(v, a, b) {
  return Math.min(b, Math.max(a, v))
}

function ss(p, a, b) {
  const x = clamp((p - a) / (b - a), 0, 1)
  return x * x * (3 - 2 * x)
}

function scale() {
  const m = innerWidth < 761
  const room = innerHeight - 64 - (m ? 300 : 60)
  sx = m ? -84 : -150
  k.value = clamp(Math.min(room / 600, m ? (innerWidth - 48) / 440 : 1), 0.42, 1)
}

let sx = -150

function pose(m, t, f, d, out) {
  mk.value.style.opacity = m.toFixed(3)
  mk.value.style.transform = `scale(${(1.9 - 0.9 * m).toFixed(3)}) rotate(${(-14 + 8 * m).toFixed(2)}deg)`
  stub.value.style.transform = `translate3d(${(sx * t - 20 * d).toFixed(1)}px,${(-34 * t + 330 * d).toFixed(1)}px,${(30 * t).toFixed(1)}px) rotateZ(${(-9 * t + 3 * d).toFixed(2)}deg) rotateY(${(14 * t - 14 * d).toFixed(2)}deg)`
  half.value.style.transform = `rotateX(${(180 * f).toFixed(2)}deg) translateZ(${f > 0.98 ? 1 : 0}px)`
  body.value.style.transform = `translate3d(0,${(350 * d).toFixed(1)}px,0) rotateZ(${(2 * f - 2 * d).toFixed(2)}deg)`
  body.value.style.opacity = (1 - out).toFixed(3)
}

function frame() {
  const r = sc.value.getBoundingClientRect()
  const span = r.height - innerHeight
  const t = span > 0 ? clamp(-r.top / span, 0, 1) : 0
  cur += (t - cur) * 0.1
  if (Math.abs(t - cur) < 0.0003) cur = t
  const p = cur
  const d = ss(p, 0.76, 0.92)
  pose(ss(p, 0.16, 0.3), ss(p, 0.36, 0.5), ss(p, 0.56, 0.7), d, ss(p, 0.88, 0.94))
  ry += (-22 + (ptr.on ? (ptr.x - 0.5) * 12 : 0) + d * 10 - ry) * 0.08
  rx += (-12 + (ptr.on ? (ptr.y - 0.5) * -7 : 0) - d * 6 - rx) * 0.08
  cam.value.style.transform = `rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg)`
  let best = 0
  for (let i = 0; i < copy.length; i++) {
    const o = clamp(1 - (Math.abs(p - centers[i]) - 0.055) / 0.045, 0, 1)
    const el = copy[i]
    el.style.opacity = o.toFixed(3)
    el.style.transform = `translate3d(0,${((p - centers[i]) * -160).toFixed(1)}px,0)`
    el.style.visibility = o > 0.01 ? 'visible' : 'hidden'
    if (o > 0.5) best = i
  }
  if (best !== idx.value) idx.value = best
  raf = requestAnimationFrame(frame)
}

onMounted(() => {
  scale()
  addEventListener('resize', scale, { passive: true })
  still.value = calm()
  if (still.value) {
    pose(1, 1, 0, 0, 0)
    return
  }
  raf = requestAnimationFrame(frame)
})

onBeforeUnmount(() => {
  cancelAnimationFrame(raf)
  removeEventListener('resize', scale)
})
</script>

<template>
  <div :class="{ still }">
    <section ref="sc" class="sc">
      <div class="sc-st">
        <div class="wrap sc-in">
          <div class="sc-cp">
            <div :ref="(el) => cp(el, 0)" class="sc-b sc-hero">
              <h1 class="sc-h1">One student. One sealed vote.</h1>
              <p class="lead">BlindTally runs campus elections the way paper ballots work: your name stays on the counterfoil, and your choice goes in the box.</p>
              <div class="actions sc-cta">
                <RouterLink v-if="auth.user" to="/elections" class="btn pri">Open elections</RouterLink>
                <template v-else>
                  <RouterLink to="/register" class="btn pri">Register to vote</RouterLink>
                  <RouterLink to="/login" class="btn">Sign in</RouterLink>
                </template>
              </div>
              <p class="sc-hint">Scroll to follow one ballot.</p>
            </div>
            <div v-for="(s, i) in steps" :key="s.t" :ref="(el) => cp(el, i + 1)" class="sc-b">
              <p class="sc-n">Step {{ i + 1 }} of 4</p>
              <h2>{{ s.t }}</h2>
              <p class="lead">{{ s.p }}</p>
            </div>
            <ol class="sc-pg" aria-hidden="true">
              <li v-for="(s, i) in steps" :key="s.t" :class="{ on: idx >= i + 1 }"></li>
            </ol>
          </div>
          <div class="sc-vw" :style="{ width: 440 * k + 'px', height: 600 * k + 'px' }" aria-hidden="true">
            <div class="sc-3d" :style="{ transform: `scale(${k})` }">
              <div ref="cam" class="cam">
                <div class="bx">
                  <div class="bx-t"><div class="bx-sl"></div></div>
                  <div class="bx-r"></div>
                  <div class="bx-f">
                    <span>Ballot box</span>
                    <span class="bx-no">Polling station 3</span>
                  </div>
                </div>
                <div class="bt">
                  <div ref="stub" class="bt-st">
                    <div class="bt-row"><b>Counterfoil</b><span>No. 004217</span></div>
                    <div class="bt-row"><span>Student ID</span><span>21-CS-0417</span></div>
                    <div class="bt-sig"></div>
                  </div>
                  <div ref="body" class="bt-bd">
                    <div class="bt-a">
                      <div class="bt-hd">
                        <b>Ballot paper</b>
                        <span>Student council 2026</span>
                      </div>
                      <p class="bt-in">Mark one box only</p>
                      <div v-for="n in names.slice(0, 2)" :key="n" class="bt-c"><i></i>{{ n }}</div>
                    </div>
                    <div ref="half" class="bt-b">
                      <div class="bt-fr">
                        <div v-for="n in names.slice(2)" :key="n" class="bt-c"><i></i>{{ n }}</div>
                        <div ref="mk" class="bt-mk">
                          <svg viewBox="0 0 40 40"><path d="M8 21l8 8L33 10" /></svg>
                        </div>
                        <div class="bt-gl"></div>
                      </div>
                      <div class="bt-bk"><span>Fold here and place in the box</span></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="sp">
      <div class="wrap sp-in">
        <div class="sp-cp">
          <h2>Two records, kept apart.</h2>
          <p class="lead">BlindTally stores who voted and what they chose in separate tables. The ballot row has no user column and no time of voting.</p>
          <p class="sp-note">Both rows are written in the same transaction, so a person with direct database access could still pair them. The app itself never does.</p>
        </div>
        <div class="sp-sl">
          <div class="slip stb">
            <p class="slip-h">Counterfoil</p>
            <p class="slip-k">participation</p>
            <ul class="slip-c">
              <li>election_id</li>
              <li>user_id</li>
            </ul>
            <p class="slip-f">One row per student per election.</p>
          </div>
          <div class="slip blt">
            <p class="slip-h">Ballot</p>
            <p class="slip-k">ballots</p>
            <ul class="slip-c">
              <li>id</li>
              <li>election_id</li>
              <li>choice_enc</li>
            </ul>
            <p class="slip-f">Encrypted choice. No name.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="end">
      <div class="wrap end-in">
        <h2>Ready to vote?</h2>
        <p class="lead">Register with your student ID, wait for an admin to approve you, then pick an open election.</p>
        <div class="actions">
          <RouterLink v-if="auth.user" to="/elections" class="btn pri">Open elections</RouterLink>
          <template v-else>
            <RouterLink to="/register" class="btn pri">Register to vote</RouterLink>
            <RouterLink to="/login" class="btn">Sign in</RouterLink>
          </template>
        </div>
      </div>
    </section>
  </div>
</template>

<style>
.sc {
  position: relative;
  height: 520vh;
}
.sc-st {
  position: sticky;
  top: 64px;
  height: calc(100vh - 64px);
  overflow: clip;
}
.sc-in {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 40px;
  height: 100%;
}
.sc-cp {
  position: relative;
  flex: 1 1 0;
  max-width: 540px;
  height: 420px;
}
.sc-b {
  position: absolute;
  left: 0;
  right: 0;
  top: 50%;
  translate: 0 -50%;
  will-change: transform, opacity;
}
.sc-h1 {
  font-size: clamp(42px, 5.3vw, 76px);
  font-stretch: 116%;
  font-weight: 800;
  line-height: 0.94;
  letter-spacing: -0.04em;
}
.sc-cta {
  margin-top: 32px;
}
.sc-hint {
  margin-top: 28px;
  font-size: 14px;
  color: var(--dim);
}
.sc-n {
  font-size: 14px;
  font-weight: 600;
  color: var(--vio);
  margin-bottom: 14px;
}
.sc-b h2 {
  font-size: clamp(32px, 4vw, 52px);
  font-stretch: 122%;
}
.sc-pg {
  position: absolute;
  left: 0;
  bottom: -40px;
  display: flex;
  gap: 6px;
  margin: 0;
  padding: 0;
  list-style: none;
}
.sc-pg li {
  width: 28px;
  height: 3px;
  border-radius: 2px;
  background: var(--line2);
  transition: background-color 0.3s var(--ease), width 0.3s var(--ease);
}
.sc-pg li.on {
  width: 44px;
  background: var(--vio);
}
.sc-vw {
  position: relative;
  flex: 0 0 auto;
}
.sc-3d {
  position: absolute;
  left: 0;
  top: 0;
  width: 440px;
  height: 600px;
  transform-origin: 0 0;
  perspective: 1600px;
  perspective-origin: 50% 20%;
}
.cam,
.cam .bx,
.cam .bt,
.cam .bt-bd,
.cam .bt-b {
  transform-style: preserve-3d;
}
.cam {
  position: absolute;
  inset: 0;
  transform: rotateX(-12deg) rotateY(-22deg);
  will-change: transform;
}

.bx {
  position: absolute;
  left: 50px;
  top: 456px;
  width: 340px;
  height: 128px;
}
.bx-t {
  position: absolute;
  left: 0;
  top: -220px;
  width: 340px;
  height: 220px;
  transform-origin: 50% 100%;
  transform: translateZ(110px) rotateX(90deg);
  background: linear-gradient(180deg, #2a3463, #1d254a);
  border: 1px solid #0f1530;
}
.bx-sl {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 210px;
  height: 14px;
  margin: -7px 0 0 -105px;
  border-radius: 7px;
  background: #070a18;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.8), 0 1px 0 rgba(255, 255, 255, 0.12);
}
.bx-r {
  position: absolute;
  left: 340px;
  top: 0;
  width: 220px;
  height: 128px;
  transform-origin: 0 50%;
  transform: translateZ(110px) rotateY(90deg);
  background: linear-gradient(90deg, #161d3c, #10152d);
}
.bx-f {
  position: absolute;
  inset: 0;
  transform: translateZ(110px);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 4px;
  background: repeating-linear-gradient(170deg, rgba(255, 255, 255, 0.035) 0 1px, transparent 1px 7px), linear-gradient(180deg, #24306a, #1a2350);
  border: 1px solid #0f1530;
  color: #e7e9f4;
  font-stretch: 125%;
  font-weight: 760;
  font-size: 22px;
  letter-spacing: 0.02em;
}
.bx-no {
  font-stretch: 100%;
  font-weight: 500;
  font-size: 12px;
  letter-spacing: 0;
  color: #aab1cf;
}

.bt {
  position: absolute;
  left: 90px;
  top: 8px;
  width: 260px;
}
.bt-st,
.bt-a,
.bt-fr,
.bt-bk {
  background: #fbfcf8;
  box-shadow: 0 0 0 1px rgba(21, 26, 46, 0.12);
}
.bt-st {
  position: relative;
  height: 78px;
  padding: 12px 16px;
  border-bottom: 1.5px dashed rgba(21, 26, 46, 0.35);
  font-size: 11px;
  color: var(--mut);
  will-change: transform;
}
.bt-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}
.bt-row b {
  color: var(--ink);
  font-stretch: 112%;
  font-size: 12px;
}
.bt-row span:last-child {
  font-family: var(--mono);
  font-size: 10.5px;
  color: var(--ink);
}
.bt-sig {
  margin-top: 10px;
  height: 1px;
  width: 60%;
  background: rgba(21, 26, 46, 0.3);
}
.bt-bd {
  position: relative;
  will-change: transform, opacity;
}
.bt-a {
  position: relative;
  height: 152px;
  padding: 14px 16px 0;
}
.bt-hd {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--ink);
}
.bt-hd b {
  font-stretch: 125%;
  font-weight: 800;
  font-size: 17px;
  letter-spacing: -0.02em;
}
.bt-hd span {
  font-size: 10.5px;
  color: var(--mut);
}
.bt-in {
  margin: 8px 0 6px;
  font-size: 10.5px;
  color: var(--mut);
}
.bt-c {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 40px;
  border-bottom: 1px solid rgba(21, 26, 46, 0.12);
  font-size: 13.5px;
  font-weight: 560;
}
.bt-c i {
  width: 20px;
  height: 20px;
  border: 1.5px solid var(--ink);
  border-radius: 3px;
}
.bt-b {
  position: relative;
  height: 152px;
  transform-origin: 50% 0;
  will-change: transform;
}
.bt-fr,
.bt-bk {
  position: absolute;
  inset: 0;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
}
.bt-fr {
  padding: 0 16px;
}
.bt-mk {
  position: absolute;
  left: 12px;
  top: 45px;
  width: 30px;
  height: 30px;
  opacity: 0;
}
.bt-mk svg {
  width: 100%;
  height: 100%;
}
.bt-mk path {
  fill: none;
  stroke: var(--vio);
  stroke-width: 5;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.bt-gl {
  position: absolute;
  left: 16px;
  right: 16px;
  bottom: 14px;
  height: 44px;
  background: repeating-radial-gradient(ellipse at 50% 120%, rgba(36, 52, 111, 0.22) 0 1px, transparent 1px 5px);
  border-radius: 3px;
}
.bt-bk {
  transform: rotateX(180deg);
  display: flex;
  align-items: center;
  justify-content: center;
  background: repeating-radial-gradient(circle at 30% 40%, rgba(106, 44, 158, 0.13) 0 1px, transparent 1px 6px), repeating-radial-gradient(circle at 75% 70%, rgba(36, 52, 111, 0.13) 0 1px, transparent 1px 7px), #f3f4ef;
}
.bt-bk span {
  padding: 6px 10px;
  background: #fbfcf8;
  border: 1px solid rgba(21, 26, 46, 0.2);
  font-size: 11px;
  color: var(--mut);
}

.sp {
  position: relative;
  z-index: 1;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  background: rgba(227, 232, 225, 0.72);
}
.sp-in {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 56px;
  padding-top: 112px;
  padding-bottom: 112px;
}
.sp-cp {
  flex: 1 1 380px;
  min-width: 0;
}
.sp-note {
  margin-top: 20px;
  padding-left: 14px;
  border-left: 3px solid var(--vio);
  max-width: 50ch;
  color: var(--mut);
  font-size: 15px;
}
.sp-sl {
  flex: 1 1 420px;
  display: flex;
  gap: 0;
  align-items: stretch;
}
.slip {
  flex: 1;
  padding: 22px 22px 20px;
  background: #fbfcf8;
  box-shadow: 0 1px 0 rgba(21, 26, 46, 0.06), 0 18px 34px -24px rgba(21, 26, 46, 0.5);
  border: 1px solid rgba(21, 26, 46, 0.12);
}
.stb {
  flex: 0 0 42%;
  border-right: 1.5px dashed rgba(21, 26, 46, 0.35);
  border-radius: 6px 0 0 6px;
  transform: translateY(14px) rotate(-1.5deg);
}
.blt {
  border-left: 0;
  border-radius: 0 6px 6px 0;
}
.slip-h {
  font-stretch: 122%;
  font-weight: 780;
  font-size: 20px;
  letter-spacing: -0.02em;
}
.slip-k {
  margin-top: 4px;
  font-family: var(--mono);
  font-size: 12px;
  color: var(--vio);
}
.slip-c {
  margin: 16px 0;
  padding: 0;
  list-style: none;
  font-family: var(--mono);
  font-size: 13px;
}
.slip-c li {
  padding: 7px 0;
  border-bottom: 1px solid rgba(21, 26, 46, 0.1);
}
.slip-f {
  font-size: 14px;
  color: var(--mut);
}

.end {
  position: relative;
  z-index: 1;
}
.end-in {
  padding-top: 120px;
  padding-bottom: 80px;
  max-width: 760px;
  margin-left: max(0px, calc((100% - 1160px) / 2));
}
.end-in h2 {
  font-size: clamp(36px, 5vw, 64px);
  font-stretch: 125%;
  font-weight: 800;
}
.end-in .actions {
  margin-top: 32px;
}

@media (max-width: 760px) {
  .sc {
    height: 480vh;
  }
  .sc-in {
    flex-direction: column;
    justify-content: flex-start;
    align-items: stretch;
    gap: 12px;
    padding-top: 20px;
  }
  .sc-cp {
    flex: 0 0 280px;
    height: 280px;
    max-width: none;
  }
  .sc-b {
    top: 0;
    translate: none;
  }
  .sc-h1 {
    font-size: 44px;
  }
  .sc-b h2 {
    font-size: 30px;
  }
  .sc-b .lead {
    font-size: 16px;
  }
  .sc-cta {
    margin-top: 20px;
  }
  .sc-hint {
    display: none;
  }
  .sc-pg {
    bottom: 0;
  }
  .sc-vw {
    align-self: center;
  }
  .sp-in {
    padding-top: 80px;
    padding-bottom: 80px;
  }
  .end-in {
    padding-top: 88px;
  }
}

.still .sc {
  height: auto;
}
.still .sc-st {
  position: static;
  height: auto;
  padding: 48px 0;
}
.still .sc-in {
  flex-wrap: wrap;
  align-items: flex-start;
}
.still .sc-cp {
  height: auto;
  flex: 1 1 360px;
  display: grid;
  gap: 40px;
}
.still .sc-b {
  position: static;
  translate: none;
}
.still .sc-pg {
  display: none;
}
</style>
