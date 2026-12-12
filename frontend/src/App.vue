<script setup>
import { watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { auth, logout } from './auth'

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
  <header class="bar-top">
    <div class="wrap in">
      <RouterLink to="/" class="brand">BlindTally</RouterLink>
      <nav class="links" aria-label="Main">
        <template v-if="auth.user">
          <RouterLink to="/elections" class="keep">Elections</RouterLink>
          <RouterLink v-if="auth.user.role === 'admin'" to="/admin">Admin</RouterLink>
          <RouterLink to="/password">Password</RouterLink>
        </template>
        <RouterLink to="/status">Status</RouterLink>
        <template v-if="auth.user">
          <span class="who mono">{{ auth.user.email }}</span>
          <button class="btn sm" @click="out">Sign out</button>
        </template>
        <template v-else>
          <RouterLink to="/login" class="keep">Sign in</RouterLink>
          <RouterLink to="/register" class="btn sm">Register</RouterLink>
        </template>
      </nav>
    </div>
  </header>
  <main>
    <RouterView :key="route.fullPath" />
  </main>
  <footer class="foot">
    <div class="wrap in">
      <span class="mono">Data Communication and Computer Networks Lab. Project 01.</span>
      <span class="mono">Saad Yasir and Ahmed Rana</span>
    </div>
  </footer>
</template>

<style scoped>
.bar-top {
  position: sticky;
  top: 0;
  z-index: 5;
  height: 64px;
  background: var(--bg);
  border-bottom: 1px solid var(--line);
}

.in {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp3);
  height: 100%;
}

.brand {
  font-family: 'Bricolage Grotesque Variable', sans-serif;
  font-weight: 700;
  font-size: 22px;
  letter-spacing: -0.02em;
}

.links {
  display: flex;
  align-items: center;
  gap: var(--sp4);
  font-size: 15px;
}

.links a:not(.btn) {
  color: var(--mut);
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
}

.foot {
  border-top: 1px solid var(--line);
  padding: var(--sp5) 0 var(--sp6);
}

.foot .in {
  flex-wrap: wrap;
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
