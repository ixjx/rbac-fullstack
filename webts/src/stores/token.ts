import { defineStore } from 'pinia'

export const useTokenStore = defineStore('token', () => {
  const access_token = ref('')

  const token = computed(() => access_token.value || window.localStorage.getItem('access_token'))

  function setToken(token: string) {
    access_token.value = token
    window.localStorage.setItem('access_token', token)
  }

  return { token, setToken }
})
