export const hooks = { lost: null }

export async function api(path, opt = {}) {
  const init = { method: opt.method || 'GET', headers: {} }
  if (opt.body !== undefined) {
    init.headers['Content-Type'] = 'application/json'
    init.body = JSON.stringify(opt.body)
  }
  let res
  try {
    res = await fetch('/api/v1' + path, init)
  } catch {
    return { ok: false, status: 0, error: 'cannot reach the server', data: null }
  }
  let j = null
  try {
    j = await res.json()
  } catch {
    j = null
  }
  if (!j) return { ok: false, status: res.status, error: 'server error', data: null }
  if (res.status === 401 && path !== '/auth/login' && hooks.lost) hooks.lost()
  return { ok: res.ok && j.success === true, status: res.status, error: j.error, data: j.data }
}
