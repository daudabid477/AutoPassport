import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from '../auth'

const routes = [
  { path: '/', redirect: '/vehicles' },
  { path: '/login', name: 'login', component: () => import('../views/LoginView.vue'), meta: { public: true } },
  { path: '/register', name: 'register', component: () => import('../views/RegisterView.vue'), meta: { public: true } },
  { path: '/change-password', name: 'change-password', component: () => import('../views/ChangePasswordView.vue') },
  { path: '/vehicles', name: 'vehicles', component: () => import('../views/VehicleListView.vue') },
  { path: '/vehicles/new', name: 'vehicle-new', component: () => import('../views/VehicleFormView.vue') },
  { path: '/vehicles/:id', name: 'vehicle-history', component: () => import('../views/VehicleHistoryView.vue') },
  { path: '/admin/logs', name: 'admin-logs', component: () => import('../views/AdminLogView.vue'), meta: { admin: true } },
  { path: '/:pathMatch(.*)*', redirect: '/vehicles' },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(async (to) => {
  if (!auth.loaded) await loadUser()
  if (to.meta.public) return auth.user ? '/vehicles' : true
  if (!auth.user) return '/login'
  if (to.meta.admin && auth.user.role !== 'admin') return '/vehicles'
  return true
})

export default router