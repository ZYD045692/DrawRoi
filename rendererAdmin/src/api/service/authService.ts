import request from '@/utils/request'

export interface LoginParams {
  email: string
  password: string
}

export interface AdminAuthInfo {
  id: string
  name: string
  email: string
  avatar?: string
  role: number
  token: string
  refreshToken: string
}

export interface AdminProfileInfo {
  id: string
  name: string
  email: string
  avatar?: string
  role: number
}

export function adminLogin(params: LoginParams): Promise<AdminAuthInfo> {
  return request.post('/admin/login', params)
}

export function adminLogout(): Promise<null> {
  return request.post('/admin/logout')
}

export function getAdminInfo(): Promise<AdminProfileInfo> {
  return request.get('/admin/me')
}

export function updateAdminInfo(params: { avatar?: string }): Promise<AdminProfileInfo> {
  return request.put('/admin/me', params)
}

export function refreshAdminToken(refreshToken: string): Promise<{ token: string; refreshToken: string }> {
  return request.post('/admin/refresh', { refreshToken })
}
