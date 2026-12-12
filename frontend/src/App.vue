<script setup>
import { watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { auth, logout } from './auth'
import Paper from './components/Paper.vue'
import Foot from './components/Foot.vue'

const route = useRoute()
const router = useRouter()

watch(
  () => auth.user,
  (u) => {
    if (!u && route.meta.auth) router.push({ path: '/login', query: { next: route.fullPath } })
  }
)

async function out() {
  await router.push('/')
  await logout()
}
</script>

<template>
  <Paper />
  <header class="bar-top">
    <div class="wrap in">
      <RouterLink to="/" class="brand">
        <svg class="mark" width="26" height="26" viewBox="0 0 26 26" aria-hidden="true">
          <path d="M3 11h20v12H3z" />
          <path d="M8 11V3h10v8" />
          <path d="M10 7.5l2 2 4-4" />
          <path d="M9 15h8" />
        </svg>
        BlindTally
      </RouterLink>
      <nav class="links" aria-label="Main">
        <template v-if="auth.user">
          <RouterLink to="/elections" class="keep">Elections</RouterLink>
          <RouterLink v-if="auth.user.role === 'admin'" to="/admin">Admin</RouterLink>
          <RouterLink to="/password">Password</RouterLink>
        </template>
        <RouterLink to="/status">Status</RouterLink>
        <template v-if="auth.user">
          <span class="who">{{ auth.user.email }}</span>
          <button class="btn sm" @click="out">Sign out</button>
        </template>
        <template v-else>
          <RouterLink to="/login" class="keep">Sign in</RouterLink>
          <RouterLink to="/register" class="btn sm pri">Register</RouterLink>
        </template>
      </nav>
    </div>
  </header>
  <main>
    <RouterView :key="route.fullPath" />
  </main>
  <Foot />
</template>

<style scoped>
.bar-top {
  position: sticky;
  top: 0;
  z-index: 5;
  height: 64px;
  background: rgba(237, 240, 234, 0.94);
  border-bottom: 1px solid var(--line);
}

main {
  position: relative;
  z-index: 1;
  flex: 1;
}

.in {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp3);
  height: 100%;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-stretch: 122%;
  font-weight: 780;
  font-size: 21px;
  letter-spacing: -0.03em;
}

.mark path {
  fill: none;
  stroke: var(--ink);
  stroke-width: 1.6;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.mark path:nth-child(3) {
  stroke: var(--vio);
  stroke-width: 2;
}

.links {
  display: flex;
  align-items: center;
  gap: var(--sp4);
  font-size: 15px;
}

.links a:not(.btn) {
  color: var(--mut);
  transition: color 0.15s var(--ease);
}

.links a:not(.btn):hover,
.links a.router-link-active:not(.btn) {
  color: var(--ink);
}

.who {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 14px;
  color: var(--dim);
}

@media (max-width: 800px) {
  .who {
    display: none;
  }
  .links {
    gap: var(--sp3);
  }
}

@media (max-width: 560px) {
  .links a:not(.btn):not(.keep) {
    display: none;
  }
}
</style>
