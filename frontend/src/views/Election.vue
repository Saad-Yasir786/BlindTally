<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import { auth } from '../auth'

const id = useRoute().params.id
const e = ref(null)
const res = ref(null)
const err = ref('')
const busy = ref(true)
const pick = ref(null)
const step = ref('pick')
const sending = ref(false)
const verr = ref('')
const name = ref('')
const aerr = ref('')
const asking = ref(false)
const now = ref(Date.now())
let tm = null

const isAdmin = computed(() => auth.user?.role === 'admin')
const canVote = computed(
  () => e.value && e.value.state === 'open' && !e.value.has_voted && auth.user?.role === 'user' && auth.user?.is_approved
)
const picked = computed(() => (e.value ? e.value.candidates.find((c) => c.id === pick.value) : null))
const names = { scheduled: 'Upcoming', open: 'Open', closed: 'Closed' }

async function load() {
  const r = await api('/elections/' + id)
  busy.value = false
  if (!r.ok) {
    err.value = r.status === 404 ? 'election not found' : r.error
    return
  }
  e.value = r.data
  if (r.data.state === 'closed') {
    const t = await api('/elections/' + id + '/results')
    res.value = t.ok ? t.data : null
  }
}

onMounted(() => {
  load()
  tm = setInterval(() => {
    now.value = Date.now()
    const x = e.value
    if (!x || x.state === 'closed') return
    if (now.value >= Date.parse(x.close_at) || (x.state === 'scheduled' && now.value >= Date.parse(x.open_at))) load()
  }, 15000)
})

onBeforeUnmount(() => clearInterval(tm))

function when(iso) {
  return new Date(iso).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })
}

function left(iso) {
  const m = Math.max(0, Math.floor((Date.parse(iso) - now.value) / 60000))
  const d = Math.floor(m / 1440)
  const h = Math.floor((m % 1440) / 60)
  if (d) return d + 'd ' + h + 'h'
  if (h) return h + 'h ' + (m % 60) + 'm'
  return m + 'm'
}

function pct(v) {
  return res.value && res.value.total_ballots ? Math.round((v / res.value.total_ballots) * 100) : 0
}

async function cast() {
  verr.value = ''
  sending.value = true
  const r = await api('/elections/' + id + '/vote', { method: 'POST', body: { candidate_id: pick.value } })
  sending.value = false
  if (r.ok) {
    step.value = 'done'
    e.value.has_voted = true
    return
  }
  verr.value = r.error
  step.value = 'pick'
  if (r.status === 409) await load()
}

async function addCand() {
  aerr.value = ''
  const r = await api('/admin/elections/' + id + '/candidates', { method: 'POST', body: { name: name.value } })
  if (r.ok) {
    name.value = ''
    await load()
  } else aerr.value = r.error
}

async function close() {
  if (!asking.value) {
    asking.value = true
    return
  }
  aerr.value = ''
  const r = await api('/admin/elections/' + id + '/close', { method: 'POST' })
  asking.value = false
  if (r.ok) await load()
  else aerr.value = r.error
}
</script>

<template>
  <div class="wrap page">
    <RouterLink to="/elections" class="btn bare sm" style="margin-bottom: 24px; padding-left: 0">Back to elections</RouterLink>
    <p v-if="err" class="msg err" role="alert">{{ err }}</p>
    <div v-else-if="busy" aria-hidden="true"><div class="skel"></div><div class="skel"></div></div>
    <div v-else-if="e" class="stack" style="gap: 48px">
      <section class="stack">
        <div class="actions">
          <span class="chip" :class="e.state">{{ names[e.state] }}</span>
          <span v-if="e.has_voted" class="chip good">You voted</span>
        </div>
        <h1>{{ e.title }}</h1>
        <p v-if="e.description" class="lead" style="white-space: pre-line">{{ e.description }}</p>
        <p class="muted">
          <template v-if="e.state === 'open'">Closes {{ when(e.close_at) }}. {{ left(e.close_at) }} left.</template>
          <template v-else-if="e.state === 'scheduled'">Opens {{ when(e.open_at) }}. Starts in {{ left(e.open_at) }}.</template>
          <template v-else>Closed.</template>
        </p>
      </section>

      <section v-if="e.state !== 'closed'" class="stack">
        <h2>Candidates</h2>
        <p v-if="!e.candidates.length" class="muted">No candidates yet.</p>

        <div v-if="step === 'done' || e.has_voted" class="msg ok" role="status">
          Your vote is recorded. It is stored without your name, so nobody can look it up. Results appear when the election closes.
        </div>

        <template v-else-if="canVote">
          <form v-if="step === 'pick'" @submit.prevent="step = 'confirm'" style="gap: 12px">
            <fieldset style="border: 0; padding: 0; margin: 0; display: grid; gap: 12px">
              <legend class="mono" style="margin-bottom: 12px">Choose one</legend>
              <label v-for="c in e.candidates" :key="c.id" class="opt" :class="{ on: pick === c.id }">
                <input type="radio" name="cand" :value="c.id" v-model="pick" />
                <span>{{ c.name }}</span>
              </label>
            </fieldset>
            <p v-if="verr" class="msg err" role="alert">{{ verr }}</p>
            <div class="actions"><button class="btn pri" :disabled="!pick">Review vote</button></div>
          </form>
          <div v-else class="stack">
            <p class="msg note">
              You are voting for <strong>{{ picked && picked.name }}</strong>. You cannot change it afterwards.
            </p>
            <div class="actions">
              <button class="btn pri" :disabled="sending" :aria-busy="sending" @click="cast">{{ sending ? 'Sending' : 'Confirm vote' }}</button>
              <button class="btn" :disabled="sending" @click="step = 'pick'">Back</button>
            </div>
          </div>
        </template>

        <template v-else>
          <div v-for="c in e.candidates" :key="c.id" class="row"><div class="grow t">{{ c.name }}</div></div>
          <p v-if="e.state === 'open' && auth.user?.role === 'user' && !auth.user?.is_approved" class="msg note">
            Your account is waiting for admin approval, so you cannot vote yet.
          </p>
          <p v-if="e.state === 'open' && isAdmin" class="msg note">Admins can run elections but cannot vote.</p>
        </template>
      </section>

      <section v-else class="stack">
        <h2>Results</h2>
        <p v-if="!res" class="muted">Results could not be loaded.</p>
        <template v-else>
          <p class="muted">{{ res.total_ballots }} {{ res.total_ballots === 1 ? 'ballot' : 'ballots' }} from {{ res.total_voters }} {{ res.total_voters === 1 ? 'voter' : 'voters' }}.</p>
          <div>
            <div v-for="r in res.results" :key="r.candidate_id" class="bar">
              <span>{{ r.name }}</span>
              <div class="track"><div class="fill" :style="{ width: pct(r.votes) + '%' }"></div></div>
              <span class="mono" style="text-align: right">{{ r.votes }}</span>
            </div>
          </div>
        </template>
      </section>

      <section v-if="isAdmin && e.state !== 'closed'" class="stack" style="border-top: 1px solid var(--line); padding-top: 32px">
        <h3>Admin tools</h3>
        <form v-if="e.state === 'scheduled' || e.state === 'open'" @submit.prevent="addCand" style="grid-template-columns: 1fr auto; align-items: end; gap: 12px">
          <div class="field">
            <label for="cn">Add candidate</label>
            <input id="cn" v-model="name" autocomplete="off" required />
          </div>
          <button class="btn">Add</button>
        </form>
        <p v-if="aerr" class="msg err" role="alert">{{ aerr }}</p>
        <div v-if="e.state === 'open'" class="actions">
          <button class="btn" :class="{ pri: asking }" @click="close">{{ asking ? 'Confirm close' : 'Close election' }}</button>
          <button v-if="asking" class="btn bare" @click="asking = false">Cancel</button>
          <span class="mono">Closing publishes results and cannot be undone.</span>
        </div>
      </section>
    </div>
  </div>
</template>
