<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../api'
import { loadMe } from '../auth'

const route = useRoute()
const router = useRouter()
const email = ref('')
const pw = ref('')
const err = ref('')
const busy = ref(false)

async function go() {
  err.value = ''
  busy.value = true
  const r = await api('/auth/login', { method: 'POST', body: { email: email.value, password: pw.value } })
  busy.value = false
  if (!r.ok) {
    err.value = r.error
    return
  }
  await loadMe()
  const next = route.query.next
  router.push(typeof next === 'string' && next.startsWith('/') && !next.startsWith('//') ? next : '/elections')
}
</script>

<template>
  <div class="wrap page">
    <div class="narrow stack">
      <h1>Sign in</h1>
      <form @submit.prevent="go" novalidate>
        <div class="field">
          <label for="em">Email</label>
          <input id="em" v-model="email" type="email" autocomplete="username" required />
        </div>
        <div class="field">
          <label for="pw">Password</label>
          <input id="pw" v-model="pw" type="password" autocomplete="current-password" required />
        </div>
        <p v-if="err" class="msg err" role="alert">{{ err }}</p>
        <div class="actions">
          <button class="btn pri" :disabled="busy" :aria-busy="busy">{{ busy ? 'Signing in' : 'Sign in' }}</button>
          <RouterLink to="/register" class="btn bare">Create an account</RouterLink>
        </div>
      </form>
    </div>
  </div>
</template>
