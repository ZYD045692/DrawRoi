/**
 * 用户信息验证工具
 */

/**
 * 检查邮箱格式是否正确
 * @param email 邮箱地址
 * @returns 是否为有效邮箱格式
 */
export function validateEmail(email: string): boolean {
  if (!email || typeof email !== 'string') {
    return false
  }

  // 邮箱格式正则表达式
  const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/
  return emailRegex.test(email)
}

/**
 * 检查头像网址格式是否正确
 * @param avatarUrl 头像网址
 * @returns 是否为有效网址格式
 */
export function validateAvatarUrl(avatarUrl: string): boolean {
  if (!avatarUrl || typeof avatarUrl !== 'string') {
    return false
  }

  // 网址格式正则表达式，支持 http 和 https
  const urlRegex = /^(https?:\/\/)?([\da-z.-]+)\.([a-z.]{2,6})([/\w .-]*)*\/?$/
  return urlRegex.test(avatarUrl)
}
