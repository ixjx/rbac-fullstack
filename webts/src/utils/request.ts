import axios from 'axios'

import { useTokenStore } from '@/stores/token'
import router from '@/router/index'

const request = axios.create({
  // baseURL: 'http://127.0.0.1:8000/api/v1',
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
    if (
      error.response.status === 401 &&
      error.config.url !== '/api/v1/login/' &&
      error.response.data.detail !== '用户无权限访问'
    ) {
      // token失效
      ElMessage.error('token失效，请重新登录')
      router.push({ name: 'login' })
      return
    }
    if (error.response.status === 401 && error.response.data.detail === '用户无权限访问') {
      ElMessage.error('用户无权限访问')
      router.push({ name: 'index' })
      return
    }
    return Promise.reject(error)
  },
)

export default request
