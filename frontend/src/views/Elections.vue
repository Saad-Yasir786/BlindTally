<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'
import { auth } from '../auth'

const rows = ref([])
const err = ref('')
const busy = ref(true)

onMounted(async () => {
  const r = await api('/elections')
  busy.value = false
  if (r.ok) rows.value = r.data
  else err.value = r.error
})

const names = { scheduled: 'Upcoming', open: 'Open', closed: 'Closed' }

function when(iso) {
  return new Date(iso).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })
}

function line(e) {
  if (e.state === 'open') return 'Closes ' + when(e.close_at)
  if (e.state === 'scheduled') return 'Opens ' + when(e.open_at)
  return 'Closed. Results are published.'
}
</script>

<template>
  <div class="wrap page">
    <div class="top">
      <h1>Elections</h1>
      <RouterLink v-if="auth.user?.role === 'admin'" to="/admin" class="btn">Manage</RouterLink>
    </div>
    <p v-if="auth.user && auth.user.role !== 'admin' && !auth.user.is_approved" class="msg note" role="status" style="margin-bottom: 24px">
      Your account is waiting for admin approval. You can look around, but you cannot vote yet.
    </p>
    <p v-if="err" class="msg err" role="alert">{{ err }}</p>
    <div v-if="busy" aria-hidden="true"><div class="skel"></div><div class="skel"></div><div class="skel"></div></div>
    <p v-else-if="!rows.length && !err" class="lead">No elections yet.</p>
    <div v-else>
      <div v-for="e in rows" :key="e.id" class="row">
        <div class="grow">
          <div class="t">{{ e.title }}</div>
          <div class="s">{{ line(e) }}</div>
        </div>
        <span v-if="e.has_voted" class="chip good">Voted</span>
        <span class="chip" :class="e.state">{{ names[e.state] }}</span>
        <RouterLink :to="'/elections/' + e.id" class="btn" :class="{ pri: e.state === 'open' && !e.has_voted }" style="min-width: 120px">
          {{ e.state === 'open' && !e.has_voted ? 'Vote' : e.state === 'closed' ? 'Results' : 'Details' }}
        </RouterLink>
      </div>
    </div>
  </div>
</template>
