import axios from 'axios'

import { useTokenStore } from '@/stores/token'
import router from '@/router/index'

const request = axios.create({
  baseURL: 'http://127.0.0.1:8000',
})

// 请求拦截器
request.interceptors.request.use((config) => {
  const store = useTokenStore()
  config.headers.Authorization = `Bearer ${store.token}`

  return config
})

// 响应拦截器
request.interceptors.response.use(
  (response) => response,
  (error) => {
    const store = useTokenStore()
    if (
      error.response.status === 401 &&
      error.config.url !== '/api/v1/login/' &&
      error.response.data.detail === '账号/密码有误'
    ) {
      // token失效
      ElMessage.error('token失效，请重新登录')
      store.setToken('')
      if (!store.isAuth) {
        router.push({ name: 'login' })
      }
    } else if (error.response.status === 401 && error.response.data.detail === '用户无权限访问') {
      ElMessage.error(error.response.data.detail)
      router.push({ name: 'index' })
      // return { data: { code: 401 } }
    } else {
      ElMessage.error('未知错误:' + JSON.stringify(error.response.data.detail))
    }
    return Promise.reject(error)
  },
)

export default request
