<script setup>
import { auth } from '../auth'
</script>

<template>
  <div class="h-story" id="top">
    <div class="h-stage">
      <div class="wrap h-in">
        <div class="h-copy">
          <div class="h-caps">
            <div class="h-cap h-a hk0">
              <h1 class="h-big">One student. One anonymous vote.</h1>
              <p class="lead">BlindTally is a campus voting app. Your vote is encrypted, and nothing in the database links it back to you.</p>
              <div class="actions" style="margin-top: 32px">
                <template v-if="auth.user">
                  <RouterLink to="/elections" class="btn pri">Open elections</RouterLink>
                </template>
                <template v-else>
                  <RouterLink to="/login" class="btn pri">Sign in</RouterLink>
                  <RouterLink to="/register" class="btn">Register</RouterLink>
                </template>
              </div>
            </div>
            <div class="h-cap h-a hk1">
              <h2>Register once. An admin approves you.</h2>
              <p class="lead">Your student ID is encrypted at rest. Only approved students can vote, and a session lasts 20 minutes.</p>
            </div>
            <div class="h-cap h-a hk2">
              <h2>Your choice is sealed before it is stored.</h2>
              <p class="lead">The ballot carries no name and no timestamp. Participation is recorded separately, so nobody can vote twice.</p>
            </div>
            <div class="h-cap h-a hk3">
              <h2>Results appear only after the election closes.</h2>
              <p class="lead">There is no running tally. When the admin closes the election, the box opens.</p>
            </div>
          </div>
        </div>
        <div class="h-scene" aria-hidden="true">
          <div class="h-cube h-a hspin">
            <div class="h-f" style="transform: translateZ(110px)"></div>
            <div class="h-f" style="transform: rotateY(180deg) translateZ(110px)"></div>
            <div class="h-f" style="transform: rotateY(-90deg) translateZ(110px)"></div>
            <div class="h-f" style="transform: rotateY(90deg) translateZ(110px)"></div>
            <div class="h-f" style="transform: rotateX(-90deg) translateZ(110px)"></div>
            <div class="h-f h-ring" style="transform: rotateX(-90deg) translateZ(112px) scale(1.7)"></div>
            <div class="h-f h-a hlid" style="transform: rotateX(90deg) translateZ(110px)"><div class="h-slot"></div></div>
            <div class="h-bars">
              <div class="h-bar h-a hgrow" style="height: 70%"></div>
              <div class="h-bar h-a hgrow" style="height: 100%"></div>
              <div class="h-bar h-a hgrow" style="height: 45%"></div>
            </div>
            <div class="h-bl h-a hdrop">
              <div class="h-hd"></div>
              <div class="h-op"><span class="h-dot on"></span><span class="h-ln"></span></div>
              <div class="h-op"><span class="h-dot"></span><span class="h-ln dim"></span></div>
              <div class="h-op"><span class="h-dot"></span><span class="h-ln dim"></span></div>
              <div class="h-seal h-a hseal">
                <svg width="36" height="36" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <rect x="5" y="11" width="14" height="9" />
                  <path d="M8 11V8a4 4 0 0 1 8 0v3" />
                </svg>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div class="h-rail h-a hrl"></div>
      <div class="h-hint mono h-a hk0">Scroll</div>
    </div>
  </div>

  <section class="h-sec">
    <div class="wrap h-two">
      <div class="h-half">
        <h2>Two tables, no link between them.</h2>
        <p class="lead">A ballot stores the election and the encrypted choice. Who voted is recorded in a different table, so a name can never be matched to a vote.</p>
      </div>
      <div class="h-half h-tabs">
        <div class="h-tab">
          <div class="mono h-name">participation</div>
          <div class="mono h-cols">election_id<br />user_id</div>
          <p class="muted">One row per student per election.</p>
        </div>
        <div class="h-tab acc">
          <div class="mono h-name">ballots</div>
          <div class="mono h-cols">id<br />election_id<br />choice_enc</div>
          <p class="muted">No user column. No timestamp.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="h-sec">
    <div class="wrap h-two" style="align-items: center">
      <div class="h-half">
        <h2>Ready to vote?</h2>
        <p class="lead">Register with your student ID, wait for approval, then pick an open election.</p>
      </div>
      <div class="h-half actions">
        <template v-if="auth.user">
          <RouterLink to="/elections" class="btn pri">Open elections</RouterLink>
        </template>
        <template v-else>
          <RouterLink to="/register" class="btn pri">Register</RouterLink>
          <RouterLink to="/login" class="btn">Sign in</RouterLink>
        </template>
      </div>
    </div>
  </section>
</template>

<style>
.h-big {
  font-size: clamp(40px, 5.6vw, 76px);
  line-height: 1.02;
}
.h-story .h-cap {
  margin-bottom: 40px;
}
.h-rail,
.h-hint {
  display: none;
}
.h-in {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  height: 100%;
  padding-top: 24px;
  padding-bottom: 48px;
}
.h-copy {
  flex: 1 1 420px;
  min-width: 0;
  max-width: 560px;
}
.h-scene {
  position: relative;
  width: 360px;
  height: 560px;
  perspective: 1400px;
  flex: 0 0 auto;
}
.h-cube,
.h-cube * {
  transform-style: preserve-3d;
}
.h-cube {
  position: absolute;
  left: 70px;
  top: 250px;
  width: 220px;
  height: 220px;
  transform: rotateX(-24deg) rotateY(30deg);
}
.h-f {
  position: absolute;
  inset: 0;
  border: 1px solid rgba(232, 234, 237, 0.5);
  background: rgba(232, 234, 237, 0.025);
}
.h-ring {
  border-radius: 50%;
  border-style: dashed;
  background: none;
  opacity: 0.5;
}
.h-slot {
  position: absolute;
  left: 20%;
  right: 20%;
  top: calc(50% - 2px);
  height: 4px;
  background: var(--ac);
}
.h-bars {
  position: absolute;
  left: 30px;
  right: 30px;
  bottom: 1px;
  height: 140px;
  display: flex;
  align-items: flex-end;
  gap: 14px;
}
.h-bar {
  width: 26px;
  background: var(--ac);
  transform-origin: bottom;
}
.h-bl {
  position: absolute;
  left: 65px;
  top: 20px;
  width: 90px;
  height: 130px;
  border: 1px solid var(--ink);
  background: var(--bg);
  padding: 12px;
  opacity: 0;
}
.h-hd {
  height: 3px;
  width: 60%;
  background: var(--ink);
}
.h-op {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 12px;
}
.h-hd + .h-op {
  margin-top: 16px;
}
.h-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  border: 1px solid var(--dim);
}
.h-dot.on {
  background: var(--ac);
  border-color: var(--ac);
}
.h-ln {
  flex: 1;
  height: 2px;
  background: rgba(232, 234, 237, 0.5);
}
.h-ln.dim {
  background: rgba(232, 234, 237, 0.25);
}
.h-seal {
  position: absolute;
  inset: 0;
  background: var(--bg);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
}
.h-seal svg {
  stroke: var(--ac);
  stroke-width: 1.5;
}
.h-sec {
  border-top: 1px solid var(--line);
}
.h-two {
  display: flex;
  flex-wrap: wrap;
  gap: 48px;
  padding-top: 96px;
  padding-bottom: 96px;
}
.h-half {
  flex: 1 1 360px;
  min-width: 0;
}
.h-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  align-items: stretch;
}
.h-tab {
  flex: 1 1 180px;
  border: 1px solid var(--line2);
  padding: 20px;
}
.h-tab.acc {
  border-color: var(--ac);
}
.h-name {
  color: var(--ink);
}
.h-cols {
  margin: 16px 0;
  line-height: 2;
}

@keyframes hk0 {
  0%,
  8% {
    opacity: 1;
  }
  15%,
  100% {
    opacity: 0;
  }
}
@keyframes hk1 {
  0%,
  14% {
    opacity: 0;
  }
  22%,
  36% {
    opacity: 1;
  }
  44%,
  100% {
    opacity: 0;
  }
}
@keyframes hk2 {
  0%,
  42% {
    opacity: 0;
  }
  50%,
  68% {
    opacity: 1;
  }
  76%,
  100% {
    opacity: 0;
  }
}
@keyframes hk3 {
  0%,
  74% {
    opacity: 0;
  }
  82%,
  100% {
    opacity: 1;
  }
}
@keyframes hspin {
  from {
    transform: rotateX(-24deg) rotateY(30deg);
  }
  to {
    transform: rotateX(-24deg) rotateY(210deg);
  }
}
@keyframes hdrop {
  0%,
  40% {
    opacity: 0;
    transform: translateY(-280px);
  }
  48% {
    opacity: 1;
    transform: translateY(-280px);
  }
  70% {
    opacity: 1;
    transform: translateY(0);
  }
  76%,
  100% {
    opacity: 0;
    transform: translateY(0);
  }
}
@keyframes hseal {
  0%,
  54% {
    opacity: 0;
  }
  60%,
  100% {
    opacity: 1;
  }
}
@keyframes hlid {
  0%,
  80% {
    transform: rotateX(90deg) translateZ(110px);
  }
  95%,
  100% {
    transform: rotateX(90deg) translateZ(190px);
  }
}
@keyframes hgrow {
  0%,
  84% {
    transform: scaleY(0);
  }
  96%,
  100% {
    transform: scaleY(1);
  }
}
@keyframes hrl {
  from {
    transform: scaleX(0);
  }
  to {
    transform: scaleX(1);
  }
}

@supports (animation-timeline: scroll()) {
  @media (prefers-reduced-motion: no-preference) and (min-width: 701px) {
    .h-story {
      height: 2300px;
    }
    .h-stage {
      position: sticky;
      top: 64px;
      height: 700px;
      overflow: hidden;
    }
    .h-rail,
    .h-hint {
      display: block;
      position: absolute;
    }
    .h-rail {
      left: 32px;
      right: 32px;
      bottom: 24px;
      height: 1px;
      background: var(--ac);
      transform-origin: left;
    }
    .h-hint {
      left: 32px;
      bottom: 40px;
    }
    .h-caps {
      position: relative;
      height: 340px;
    }
    .h-story .h-cap {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      margin: 0;
    }
    .h-a {
      animation-timeline: scroll(nearest);
      animation-fill-mode: both;
      animation-timing-function: linear;
      animation-range: 0px 1600px;
    }
    .hk0 {
      animation-name: hk0;
    }
    .hk1 {
      animation-name: hk1;
    }
    .hk2 {
      animation-name: hk2;
    }
    .hk3 {
      animation-name: hk3;
    }
    .hspin {
      animation-name: hspin;
    }
    .hdrop {
      animation-name: hdrop;
    }
    .hseal {
      animation-name: hseal;
    }
    .hlid {
      animation-name: hlid;
    }
    .hgrow {
      animation-name: hgrow;
    }
    .hrl {
      animation-name: hrl;
    }
  }
}

@media (max-width: 700px) {
  .h-scene {
    zoom: 0.6;
  }
}
</style>
