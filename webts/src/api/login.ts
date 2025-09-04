import request from '@/utils/request'

export type R<T> = {
  code: number
  data: T
  msg: string
}

type LoginData = {
  username: string
  password: string
}
type Token = {
  access_token: string
  token_type: string
}
// 用户登录请求
export const login = (data: LoginData) => {
  return request<Token>({
    method: 'POST',
    url: '/api/v1/login/',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    data: data,
  })
}
