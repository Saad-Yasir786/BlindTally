<script setup>
import { ref } from 'vue'
import { api } from '../api'

const email = ref('')
const sid = ref('')
const pw = ref('')
const pw2 = ref('')
const err = ref('')
const done = ref(false)
const busy = ref(false)

async function go() {
  err.value = ''
  if (pw.value.length < 10) {
    err.value = 'password must be at least 10 characters'
    return
  }
  if (pw.value !== pw2.value) {
    err.value = 'passwords do not match'
    return
  }
  busy.value = true
  const r = await api('/auth/register', { method: 'POST', body: { email: email.value, student_id: sid.value, password: pw.value } })
  busy.value = false
  if (r.ok) done.value = true
  else err.value = r.error
}
</script>

<template>
  <div class="wrap page">
    <div class="narrow stack">
      <h1>Register</h1>
      <div v-if="done" class="stack">
        <p class="msg ok" role="status">Account created. An admin has to approve it before you can vote.</p>
        <RouterLink to="/login" class="btn pri">Go to sign in</RouterLink>
      </div>
      <form v-else @submit.prevent="go" novalidate>
        <div class="field">
          <label for="em">Email</label>
          <input id="em" v-model="email" type="email" autocomplete="email" required />
        </div>
        <div class="field">
          <label for="sid">Student ID</label>
          <input id="sid" v-model="sid" autocomplete="off" placeholder="BSAI25013" required />
          <span class="hint">Stored encrypted. Letters, digits and dashes, 4 to 20 characters.</span>
        </div>
        <div class="field">
          <label for="pw">Password</label>
          <input id="pw" v-model="pw" type="password" autocomplete="new-password" required />
          <span class="hint">At least 10 characters.</span>
        </div>
        <div class="field">
          <label for="pw2">Repeat password</label>
          <input id="pw2" v-model="pw2" type="password" autocomplete="new-password" required />
        </div>
        <p v-if="err" class="msg err" role="alert">{{ err }}</p>
        <div class="actions">
          <button class="btn pri" :disabled="busy" :aria-busy="busy">{{ busy ? 'Creating' : 'Create account' }}</button>
          <RouterLink to="/login" class="btn bare">I have an account</RouterLink>
        </div>
      </form>
    </div>
  </div>
</template>
