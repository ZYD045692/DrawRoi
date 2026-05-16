import { createRouter, createWebHistory } from 'vue-router'
import i18n from '@/i18n'
import { useAuthStore } from '@/stores/auth'

const baseURL = import.meta.env.BASE_URL
const { t } = i18n.global

const router = createRouter({
  history: createWebHistory(baseURL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/home/index.vue'),
      meta: { keepAlive: true, titleKey: 'homepage' },
    },
    {
      path: '/detect',
      name: 'edit',
      component: () => import('../views/edit/index.vue'),
      meta: { keepAlive: true, titleKey: 'edit' },
    },
    {
      path: '/batch-detect',
      name: 'batch-edit',
      component: () => import('../views/batch-edit/index.vue'),
      meta: { keepAlive: true, titleKey: 'batch-edit' },
    },
    {
      path: '/console',
      name: 'console',
      component: () => import('../views/console/index.vue'),
      meta: { keepAlive: true, titleKey: 'console' },
    },
    {
      path: '/task-history',
      name: 'task-history',
      component: () => import('../views/task-history/index.vue'),
      meta: { keepAlive: true, titleKey: 'task-history' },
    },
  ],
})

// 等待 auth 状态解析完成，但不拦截路由（用户端不登录也能浏览）
router.beforeEach(async () => {
  const store = useAuthStore()
  await store.waitForAuth()
})

router.afterEach((to) => {
  const titleKey = to.meta.titleKey as string | undefined
  document.title = titleKey ? `DrawRoi - ${t(titleKey)}` : 'DrawRoi'
})

export default router
