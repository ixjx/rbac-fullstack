import request from '@/utils/request'
import type { R } from './login'

type UserOut = {
  id: number
  username: string
  phone: string
  email: string
  is_active: boolean
  is_superuser: boolean
  last_login: Date
  role_id?: number
  role?: {
    id: number
    name: string
  }
}

type PwdData = {
  password: string
  new_password: string
}

// 获取用户信息
export const getMe = () => {
  return request<R<UserOut>>({
    method: 'GET',
    url: '/api/v1/me/',
  })
}

// 修改密码
export const changePwd = (data: PwdData) => {
  return request<R<null | UserOut>>({
    method: 'POST',
    url: '/api/v1/me/',
    data: data,
  })
}
export type PermissionOut = {
  id: number
  name: string
  url: string
}
export type PermissionIn = Pick<PermissionOut, 'name' | 'url'> & { id?: number }

// 权限信息
export const getPermissions = (params = {}) => {
  return request<R<{ list: PermissionOut[]; total: number }>>({
    method: 'GET',
    url: '/api/v1/auth/permission/',
    params: params,
  })
}
export const getPermission = (id: number) => {
  return request<R<PermissionOut>>({
    method: 'GET',
    url: `/api/v1/auth/permission/${id}`,
  })
}
export const createPermission = (data: PermissionIn) => {
  return request<R<PermissionOut>>({
    method: 'POST',
    url: '/api/v1/auth/permission/',
    data: data,
  })
}
export const deletePermission = (id: number) => {
  return request({
    method: 'DELETE',
    url: `/api/v1/auth/permission/${id}`,
  })
}
export const updatePermission = (data: PermissionIn) => {
  return request<R<PermissionOut>>({
    method: 'PUT',
    url: `/api/v1/auth/permission/${data.id}`,
    data: data,
  })
}

export type RoleOut = {
  id: number
  name: string
  permission_set: PermissionOut[]
}
export type RoleIn = {
  id?: number
  name: string
}
type RolePermissionIn = {
  id_list: number[]
}
//角色信息
export const getRoles = (params = {}) => {
  return request<R<{ list: RoleOut[]; total: number }>>({
    method: 'GET',
    url: '/api/v1/auth/role/',
    params: params,
  })
}
export const getRole = (id: number) => {
  return request<R<RoleOut>>({
    method: 'GET',
    url: `/api/v1/auth/role/${id}`,
  })
}
export const createRole = (data: RoleIn) => {
  return request<R<RoleOut>>({
    method: 'POST',
    url: '/api/v1/auth/role/',
    data: data,
  })
}
export const deleteRole = (id: number) => {
  return request({
    method: 'DELETE',
    url: `/api/v1/auth/role/${id}`,
  })
}
export const updateRole = (data: RoleIn) => {
  return request<R<RoleOut>>({
    method: 'PUT',
    url: `/api/v1/auth/role/${data.id}`,
    data: data,
  })
}
// 角色添加权限
export const updateRolePermission = (id: number, data: RolePermissionIn) => {
  return request<R<RoleOut>>({
    method: 'POST',
    url: `/api/v1/auth/role/permission/${id}`,
    data: data,
  })
}
