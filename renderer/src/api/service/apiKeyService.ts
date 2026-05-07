import request from '@/utils/request'
import type { ApiKeyInfo, CreateApiKeyParams } from '@/api/model/apiKeyModel'

/**
 * 创建 API Key
 */
export function createApiKey(params: CreateApiKeyParams): Promise<ApiKeyInfo> {
  return request.post('/api-keys', params)
}

/**
 * 查询用户的 API Key 列表
 */
export function getApiKeyList(): Promise<ApiKeyInfo[]> {
  return request.get('/api-keys')
}

/**
 * 删除 API Key
 */
export function deleteApiKey(id: number): Promise<null> {
  return request.delete(`/api-keys/${id}`)
}
