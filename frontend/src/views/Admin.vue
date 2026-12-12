<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const SIZE = 20
const users = ref([])
const off = ref(0)
const uerr = ref('')
const ubusy = ref(true)

function local(d) {
  const p = (n) => String(n).padStart(2, '0')
  return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + 'T' + p(d.getHours()) + ':' + p(d.getMinutes())
}

const title = ref('')
const desc = ref('')
const openAt = ref(local(new Date()))
const closeAt = ref(local(new Date(Date.now() + 86400000)))
const cands = ref('')
const err = ref('')
const made = ref(null)
const warn = ref([])
const busy = ref(false)

async function loadUsers() {
  ubusy.value = true
  const r = await api('/admin/users?limit=' + SIZE + '&offset=' + off.value)
  ubusy.value = false
  if (r.ok) {
    users.value = r.data
    uerr.value = ''
  } else uerr.value = r.error
}

onMounted(loadUsers)

function move(n) {
  off.value = Math.max(0, off.value + n * SIZE)
  loadUsers()
}

async function approve(u) {
  const r = await api('/admin/users/' + u.id + '/approve', { method: 'PATCH' })
  if (r.ok) u.is_approved = true
  else uerr.value = r.error
}

async function create() {
  err.value = ''
  made.value = null
  warn.value = []
  const names = []
  for (const l of cands.value.split('\n')) {
    const n = l.trim()
    if (n && !names.some((x) => x.toLowerCase() === n.toLowerCase())) names.push(n)
  }
  if (names.length > 50) {
    err.value = 'at most 50 candidates'
    return
  }
  if (!openAt.value || !closeAt.value) {
    err.value = 'pick both dates'
    return
  }
  busy.value = true
  const body = {
    title: title.value,
    open_at: new Date(openAt.value).toISOString(),
    close_at: new Date(closeAt.value).toISOString()
  }
  if (desc.value.trim()) body.description = desc.value
  const r = await api('/admin/elections', { method: 'POST', body })
  if (!r.ok) {
    busy.value = false
    err.value = r.error
    return
  }
  for (const n of names) {
    const c = await api('/admin/elections/' + r.data.id + '/candidates', { method: 'POST', body: { name: n } })
    if (!c.ok) warn.value.push(n + ': ' + c.error)
  }
  busy.value = false
  made.value = r.data
  title.value = desc.value = cands.value = ''
}
</script>

<template>
  <div class="wrap page">
    <div class="stack" style="gap: 64px">
      <section class="stack">
        <h1>Create an election</h1>
        <form @submit.prevent="create" novalidate style="max-width: 640px">
          <div class="field">
            <label for="ti">Title</label>
            <input id="ti" v-model="title" autocomplete="off" required />
          </div>
          <div class="field">
            <label for="de">Description</label>
            <textarea id="de" v-model="desc"></textarea>
            <span class="hint">Optional. Up to 500 characters.</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 24px">
            <div class="field">
              <label for="oa">Opens</label>
              <input id="oa" v-model="openAt" type="datetime-local" required />
            </div>
            <div class="field">
              <label for="ca">Closes</label>
              <input id="ca" v-model="closeAt" type="datetime-local" required />
            </div>
          </div>
          <div class="field">
            <label for="cd">Candidates</label>
            <textarea id="cd" v-model="cands" placeholder="One name per line"></textarea>
            <span class="hint">Candidates are locked once the first vote is cast.</span>
          </div>
          <p v-if="err" class="msg err" role="alert">{{ err }}</p>
          <div class="actions">
            <button class="btn pri" :disabled="busy" :aria-busy="busy">{{ busy ? 'Creating' : 'Create election' }}</button>
          </div>
          <div v-if="made" class="stack">
            <p class="msg ok" role="status">Election created.</p>
            <p v-for="w in warn" :key="w" class="msg err">{{ w }}</p>
            <div class="actions"><RouterLink :to="'/elections/' + made.id" class="btn">Open it</RouterLink></div>
          </div>
        </form>
      </section>

      <section class="stack">
        <div class="top" style="margin-bottom: 0">
          <h2>Students</h2>
          <div class="actions">
            <button class="btn sm" :disabled="off === 0 || ubusy" @click="move(-1)">Previous</button>
            <button class="btn sm" :disabled="users.length < SIZE || ubusy" @click="move(1)">Next</button>
          </div>
        </div>
        <p v-if="uerr" class="msg err" role="alert">{{ uerr }}</p>
        <div v-if="ubusy && !users.length" aria-hidden="true"><div class="skel"></div><div class="skel"></div></div>
        <div v-else class="scroll-x">
          <table class="tbl">
            <thead>
              <tr><th>ID</th><th>Email</th><th>Student ID</th><th>Role</th><th>Status</th><th></th></tr>
            </thead>
            <tbody>
              <tr v-for="u in users" :key="u.id">
                <td class="mono">{{ u.id }}</td>
                <td>{{ u.email }}</td>
                <td class="mono">{{ u.student_id }}</td>
                <td>{{ u.role }}</td>
                <td><span class="chip" :class="u.is_approved ? 'good' : ''">{{ u.is_approved ? 'Approved' : 'Waiting' }}</span></td>
                <td style="text-align: right">
                  <button v-if="!u.is_approved" class="btn sm" @click="approve(u)">Approve</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  </div>
</template>
