import request from '@/utils/request'
import type { EditModel } from '@/api/model/editModel'

/**
 * 获取可用模型列表
 */
export function getModelList(): Promise<EditModel[]> {
  return request.get('/models')
}
