<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const h = ref(null)
const w = ref(null)
const err = ref('')
const busy = ref(true)

async function load() {
  busy.value = true
  const [a, b] = await Promise.all([api('/health'), api('/whoami')])
  h.value = a.ok ? a.data : null
  w.value = b.ok ? b.data : null
  err.value = !a.ok ? a.error : !b.ok ? b.error : ''
  busy.value = false
}

onMounted(load)
</script>

<template>
  <div class="wrap page">
    <div class="stack" style="max-width: 640px">
      <div class="top" style="margin-bottom: 0">
        <h1>Status</h1>
        <button class="btn sm" :disabled="busy" @click="load">Refresh</button>
      </div>
      <p class="lead" style="margin-top: 0">What the backend reports about itself and about this request.</p>
      <p v-if="err" class="msg err" role="alert">{{ err }}</p>
      <dl v-if="h || w" class="kv">
        <template v-if="h">
        <dt>Backend host</dt>
        <dd>{{ h.hostname }}</dd>
        <dt>Backend IP</dt>
        <dd>{{ h.ip }}</dd>
        <dt>Database</dt>
        <dd><span class="chip" :class="h.database ? 'good' : 'bad'">{{ h.database ? 'reachable' : 'down' }}</span></dd>
        </template>
        <template v-if="w">
        <dt>Client IP seen</dt>
        <dd>{{ w.client_ip }}</dd>
        <dt>X-Real-IP header</dt>
        <dd>{{ w.x_real_ip || 'none' }}</dd>
        <dt>Location</dt>
        <dd>{{ w.location }}</dd>
        </template>
      </dl>
      <p class="muted">
        Behind Nginx the backend sees the proxy as the client. The real address of the browser arrives in the X-Real-IP header.
      </p>
    </div>
  </div>
</template>
