import { defineStore } from 'pinia'

export const useTokenStore = defineStore('token', () => {
  const access_token = ref('')

  const token = computed(() => access_token.value || window.localStorage.getItem('access_token'))
  const isAuth = computed(() => !!token.value) // 转换成bool值

  function setToken(token) {
    access_token.value = token
    window.localStorage.setItem('access_token', token)
  }

  return { token, isAuth, setToken }
})
