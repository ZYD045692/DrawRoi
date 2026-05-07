/**
 * API Key 类型
 */
export interface ApiKeyInfo {
  id: number
  name: string
  keyValue: string
  createdAt: string
  expiresAt: string | null
  lastUsedAt: string | null
  status: number // 0=禁用, 1=启用
}

/**
 * 创建 API Key 请求参数
 */
export interface CreateApiKeyParams {
  name: string
}
