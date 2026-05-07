import request from '@/utils/request'
import type {
  BatchEditTask,
  CreateBatchTaskParams,
  CreateSingleTaskParams,
  EditTask,
  QueryTaskParams,
  TaskStatusResponse,
} from '@/api/model/editTaskModel'
import type { PaginatedData } from '@/api/model/commonModel'

/**
 * 创建单图检测任务
 */
export function createSingleTask(params: CreateSingleTaskParams): Promise<EditTask> {
  const formData = new FormData()
  formData.append('name', params.name)
  formData.append('opt_image', params.opt_image)
  formData.append('sar_image', params.sar_image)

  return request.post('/' + params.model, formData)
}

/**
 * 创建批量检测任务
 */
export function createBatchTask(params: CreateBatchTaskParams): Promise<BatchEditTask> {
  const formData = new FormData()
  formData.append('name', params.name)
  formData.append('zip_file', params.zip_file)

  return request.post('/' + params.model, formData)
}

/**
 * 查询任务详情
 */
export function getTaskDetail(id: number): Promise<EditTask | BatchEditTask> {
  return request.get(`/tasks/${id}`)
}

/**
 * 轮询任务状态
 */
export function getTaskStatus(id: number): Promise<TaskStatusResponse> {
  return request.get(`/tasks/${id}/status`)
}

/**
 * 查询任务历史列表（分页）
 */
export function getTaskList(params?: QueryTaskParams): Promise<PaginatedData<EditTask | BatchEditTask>> {
  return request.get('/tasks', { params })
}

/**
 * 删除任务
 */
export function deleteTask(id: number): Promise<null> {
  return request.delete(`/tasks/${id}`)
}

/**
 * 下载单任务检测结果
 * @param id 任务ID
 * @param type result=变化检测图, heatmap=热力图, all=全部打包ZIP
 */
export function downloadTaskResult(id: number, type: 'result' | 'heatmap' | 'all' = 'result'): Promise<Blob> {
  return request.get(`/tasks/${id}/download`, {
    params: { type },
    responseType: 'blob',
  })
}

/**
 * 下载批量任务结果（ZIP）
 */
export function downloadBatchResult(id: number): Promise<Blob> {
  return request.get(`/tasks/${id}/download/batch`, {
    responseType: 'blob',
  })
}
