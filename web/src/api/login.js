import request from '@/utils/request'

// 用户登录请求
export const login = (data) => {
  return request({
    method: 'POST',
    url: '/api/v1/login/',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    data: data,
  })
}
