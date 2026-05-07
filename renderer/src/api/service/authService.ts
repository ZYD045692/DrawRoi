import request from '@/utils/request'
import type { AuthUserInfo, LoginParams, RegisterParams, UpdateUserParams, UserInfo } from '@/api/model/userInfoModel'

/**
 * 用户注册
 */
export function register(params: RegisterParams): Promise<AuthUserInfo> {
  return request.post('/auth/register', params)
}

/**
 * 用户登录
 */
export function login(params: LoginParams): Promise<AuthUserInfo> {
  return request.post('/auth/login', params)
}

/**
 * 退出登录
 */
export function logout(): Promise<null> {
  return request.post('/auth/logout')
}

/**
 * 获取当前用户信息
 */
export function getCurrentUser(): Promise<UserInfo> {
  return request.get('/auth/me')
}

/**
 * 更新当前用户信息
 */
export function updateCurrentUser(params: UpdateUserParams): Promise<UserInfo> {
  return request.put('/auth/me', params)
}

/**
 * 刷新用户访问令牌
 */
export function refreshUserToken(refreshToken: string): Promise<{ token: string; refreshToken: string }> {
  return request.post('/auth/refresh', { refreshToken })
}
