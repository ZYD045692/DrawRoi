// 定义用户信息类型
export interface UserInfo {
  id: string
  name: string
  firstName: string // 名
  lastName: string // 姓
  email?: string
  avatar?: string // 头像链接
}

/**
 * 登录/注册成功后的响应数据（含 token）
 */
export interface AuthUserInfo extends UserInfo {
  token: string
  refreshToken: string
}

/**
 * 用户注册请求参数
 */
export interface RegisterParams {
  name: string
  email: string
  password: string
}

/**
 * 用户登录请求参数
 */
export interface LoginParams {
  email: string
  password: string
}

/**
 * 更新当前用户信息请求参数
 */
export interface UpdateUserParams {
  email?: string
  avatar?: string
}
