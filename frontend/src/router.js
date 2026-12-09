import { createRouter, createWebHistory } from 'vue-router'

const routes = [{ path: '/:rest(.*)*', component: () => import('./views/Missing.vue') }]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
