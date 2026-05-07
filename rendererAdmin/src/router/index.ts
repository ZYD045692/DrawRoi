import { createRouter, createWebHashHistory } from 'vue-router'
import { useAdminAuthStore } from '@/stores/adminAuth'
import { getPageTitle } from '@/utils/pages'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/login/index.vue'),
    },
    {
      path: '/',
      name: 'dashboard',
      component: () => import('@/views/dashboard/index.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/users',
      name: 'users',
      component: () => import('@/views/users/index.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/tasks',
      name: 'tasks',
      component: () => import('@/views/tasks/index.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/task/:id',
      name: 'task-detail',
      component: () => import('@/views/task-detail/index.vue'),
      meta: { requiresAuth: true },
      props: true,
    },
    {
      path: '/review',
      name: 'review',
      component: () => import('@/views/review/index.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/marks',
      name: 'marks',
      component: () => import('@/views/marks/index.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/models',
      name: 'models',
      component: () => import('@/views/models/index.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/admins',
      name: 'admins',
      component: () => import('@/views/admins/index.vue'),
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach(async (to) => {
  const store = useAdminAuthStore()
  await store.waitForAuth()

  if (to.meta.requiresAuth && !store.isLoggedIn) {
    return '/login'
  }
  if (to.path === '/login' && store.isLoggedIn) {
    return '/'
  }
})

router.afterEach((to) => {
  document.title = getPageTitle(to.path)
})

export default router
