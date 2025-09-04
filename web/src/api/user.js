import request from '@/utils/request'

// 获取用户信息
export const getMe = () => {
  return request({
    method: 'GET',
    url: '/api/v1/me/',
  })
}
// 修改用户信息
export const changeInfo = (data) => {
  return request({
    method: 'POST',
    url: '/api/v1/me/',
    data: data,
  })
}
// 修改密码
export const changePwd = (data) => {
  return request({
    method: 'POST',
    url: '/api/v1/me/password/',
    data: data,
  })
}

// 权限信息
export const getPermissions = (params = {}) => {
  return request({
    method: 'GET',
    url: '/api/v1/auth/permission/',
    params: params,
  })
}
export const getPermission = (id) => {
  return request({
    method: 'GET',
    url: `/api/v1/auth/permission/${id}`,
  })
}
export const createPermission = (data) => {
  return request({
    method: 'POST',
    url: '/api/v1/auth/permission/',
    data: data,
  })
}
export const deletePermission = (id) => {
  return request({
    method: 'DELETE',
    url: `/api/v1/auth/permission/${id}`,
  })
}
export const updatePermission = (data) => {
  return request({
    method: 'PUT',
    url: `/api/v1/auth/permission/${data.id}`,
    data: data,
  })
}

//角色信息
export const getRoles = (params = {}) => {
  return request({
    method: 'GET',
    url: '/api/v1/auth/role/',
    params: params,
  })
}
export const getRole = (id) => {
  return request({
    method: 'GET',
    url: `/api/v1/auth/role/${id}`,
  })
}
export const createRole = (data) => {
  return request({
    method: 'POST',
    url: '/api/v1/auth/role/',
    data: data,
  })
}
export const deleteRole = (id) => {
  return request({
    method: 'DELETE',
    url: `/api/v1/auth/role/${id}`,
  })
}
export const updateRole = (data) => {
  return request({
    method: 'PUT',
    url: `/api/v1/auth/role/${data.id}`,
    data: data,
  })
}
// 角色添加权限
export const updateRolePermission = (id, data) => {
  return request({
    method: 'POST',
    url: `/api/v1/auth/role/permission/${id}`,
    data: data,
  })
}

// 用户信息
export const getUsers = (params = {}) => {
  return request({
    method: 'GET',
    url: '/api/v1/auth/user/',
    params: params,
  })
}
export const getUser = (id) => {
  return request({
    method: 'GET',
    url: `/api/v1/auth/user/${id}`,
  })
}
export const createUser = (data) => {
  return request({
    method: 'POST',
    url: '/api/v1/auth/user/',
    data: data,
  })
}
export const deleteUser = (id) => {
  return request({
    method: 'DELETE',
    url: `/api/v1/auth/user/${id}`,
  })
}
export const updateUser = (data) => {
  return request({
    method: 'PUT',
    url: `/api/v1/auth/user/${data.id}`,
    data: data,
  })
}
export const updateUserActive = (id, data) => {
  return request({
    method: 'POST',
    url: `/api/v1/auth/user/${id}`,
    data: data,
  })
}
