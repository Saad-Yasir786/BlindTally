import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadMe } from './auth'

const routes = [
  { path: '/', component: () => import('./views/Home.vue') },
  { path: '/login', component: () => import('./views/Login.vue'), meta: { guest: true } },
  { path: '/register', component: () => import('./views/Register.vue'), meta: { guest: true } },
  { path: '/password', component: () => import('./views/Password.vue'), meta: { auth: true } },
  { path: '/elections', component: () => import('./views/Elections.vue'), meta: { auth: true } },
  { path: '/elections/:id(\\d+)', component: () => import('./views/Election.vue'), meta: { auth: true } },
  { path: '/admin', component: () => import('./views/Admin.vue'), meta: { auth: true, admin: true } },
  { path: '/status', component: () => import('./views/Status.vue') },
  { path: '/:rest(.*)*', component: () => import('./views/Missing.vue') }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach(async (to) => {
  if (!auth.ready || to.meta.auth) await loadMe()
  if (to.meta.auth && !auth.user) return { path: '/login', query: { next: to.fullPath } }
  if (to.meta.admin && auth.user && auth.user.role !== 'admin') return '/elections'
  if (to.meta.guest && auth.user) return '/elections'
})

export default router
