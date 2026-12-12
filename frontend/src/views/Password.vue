<script setup>
import { ref } from 'vue'
import { api } from '../api'

const cur = ref('')
const nw = ref('')
const nw2 = ref('')
const err = ref('')
const ok = ref(false)
const busy = ref(false)

async function go() {
  err.value = ''
  ok.value = false
  if (nw.value.length < 10) {
    err.value = 'new password must be at least 10 characters'
    return
  }
  if (nw.value !== nw2.value) {
    err.value = 'new passwords do not match'
    return
  }
  busy.value = true
  const r = await api('/auth/change-password', { method: 'POST', body: { current_password: cur.value, new_password: nw.value } })
  busy.value = false
  if (r.ok) {
    ok.value = true
    cur.value = nw.value = nw2.value = ''
  } else err.value = r.error
}
</script>

<template>
  <div class="wrap page">
    <div class="narrow stack">
      <h1>Change password</h1>
      <form @submit.prevent="go" novalidate>
        <div class="field">
          <label for="cur">Current password</label>
          <input id="cur" v-model="cur" type="password" autocomplete="current-password" required />
        </div>
        <div class="field">
          <label for="nw">New password</label>
          <input id="nw" v-model="nw" type="password" autocomplete="new-password" required />
          <span class="hint">At least 10 characters. Other sessions are signed out.</span>
        </div>
        <div class="field">
          <label for="nw2">Repeat new password</label>
          <input id="nw2" v-model="nw2" type="password" autocomplete="new-password" required />
        </div>
        <p v-if="err" class="msg err" role="alert">{{ err }}</p>
        <p v-if="ok" class="msg ok" role="status">Password changed.</p>
        <div class="actions">
          <button class="btn pri" :disabled="busy" :aria-busy="busy">{{ busy ? 'Saving' : 'Change password' }}</button>
        </div>
      </form>
    </div>
  </div>
</template>
