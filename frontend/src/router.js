import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadMe } from './auth'

const routes = [
  { path: '/login', component: () => import('./views/Login.vue'), meta: { guest: true } },
  { path: '/register', component: () => import('./views/Register.vue'), meta: { guest: true } },
  { path: '/password', component: () => import('./views/Password.vue'), meta: { auth: true } },
  { path: '/:rest(.*)*', component: () => import('./views/Missing.vue') }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach(async (to) => {
  if (!auth.ready) await loadMe()
  if (to.meta.auth && !auth.user) return { path: '/login', query: { next: to.fullPath } }
  if (to.meta.admin && auth.user && auth.user.role !== 'admin') return '/elections'
  if (to.meta.guest && auth.user) return '/elections'
})

export default router
