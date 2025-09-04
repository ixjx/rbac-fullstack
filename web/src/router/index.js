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
          component: () => import('@/views/MeView.vue'),
          meta: { title: '默认页' },
        },
        {
          path: '/user',
          name: 'user',
          component: () => import('@/views/user/UserView.vue'),
          meta: { title: '用户列表' },
        },
        {
          path: '/role',
          name: 'role',
          component: () => import('@/views/user/RoleView.vue'),
          meta: { title: '角色列表' },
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
          meta: { title: '权限列表' },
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
  // 如果需要登录验证，但是没登录，则跳转到登录页面
  if (to.matched.some((r) => r.meta?.requiresAuth) && !store.isAuth) {
    next({ name: 'login', query: { redirect: to.fullPath } })
    return
  }

  // 如果已经登录，访问登录页面，则跳转到首页
  if (to.name === 'login') {
    if (store.isAuth) {
      next({ name: 'index' })
      return
    }
  }

  // 如果不需要登录验证，直接放行
  next()
})

export default router
