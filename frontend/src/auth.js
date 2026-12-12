import { reactive } from 'vue'
import { api, hooks } from './api'

export const auth = reactive({ user: null, ready: false })

hooks.lost = () => {
  auth.user = null
}

export async function loadMe() {
  const r = await api('/auth/me')
  auth.user = r.ok ? r.data : null
  auth.ready = true
}

export async function logout() {
  await api('/auth/logout', { method: 'POST' })
  auth.user = null
}
