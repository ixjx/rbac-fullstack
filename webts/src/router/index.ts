import { createRouter, createWebHistory } from 'vue-router'

import AppLayout from '@/components/layout/AppLayout.vue'
import IndexView from '@/views/IndexView.vue'
import { useTokenStore } from '@/stores/token'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/login/LoginView.vue'),
    },
    {
      path: '/',
      name: 'home',
      component: AppLayout,
      meta: { requiresAuth: true, title: '首页' },
      children: [
        {
          path: '',
          name: 'index',
          component: IndexView,
          meta: { title: '默认页' },
        },
        {
          path: '/role',
          name: 'role',
          component: () => import('@/views/user/RoleView.vue'),
          meta: { title: '角色管理' },
        },
        {
          path: '/role/permission/:id',
          name: 'role-alloc-permission',
          component: () => import('@/views/user/RoleAllocPermissionView.vue'),
          props: true,
          meta: { title: '权限分配' },
        },
        {
          path: '/permission',
          name: 'permission',
          component: () => import('@/views/user/PermissionView.vue'),
          meta: { title: '权限管理' },
        },
        {
          path: '/me',
          name: 'me',
          component: () => import('@/views/MeView.vue'),
          meta: { title: '个人中心' },
        },
        {
          path: '/:xxx(.*)*',
          name: '404',
          component: () => import('@/views/ErrorPage.vue'),
        },
      ],
    },
  ],
})

router.beforeEach((to, from, next) => {
  const store = useTokenStore()
  if (to.matched.some((r) => r.meta?.requiresAuth)) {
    if (!store.token) {
      next({ name: 'login', query: { redirect: to.fullPath } })
      return
    }
  }

  next()
})

export default router
