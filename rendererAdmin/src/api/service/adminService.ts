import request from '@/utils/request'
import type {
  AdminTaskInfo,
  AdminTaskDetail,
  AdminUserInfo,
  AdminModelInfo,
  QueryTaskParams,
  QueryUserParams,
  QueryModelParams,
  QueryMarkParams,
  QueryAdminParams,
  TaskListResponse,
  UserListResponse,
  ModelListResponse,
  MarkListResponse,
  AdminListResponse,
} from '@/api/model/adminModel'

export function getUserList(params?: QueryUserParams): Promise<UserListResponse> {
  return request.get('/admin/users', { params })
}

export function getAllTaskList(params?: QueryTaskParams): Promise<TaskListResponse> {
  return request.get('/admin/tasks', { params })
}

export function getAdminTaskDetail(id: number): Promise<AdminTaskInfo> {
  return request.get(`/admin/tasks/${id}`)
}

export function getAdminTaskDetails(id: number): Promise<AdminTaskDetail[]> {
  return request.get(`/admin/tasks/${id}/details`)
}

export function deleteAdminTask(id: number): Promise<null> {
  return request.delete(`/admin/tasks/${id}`)
}

export function downloadAdminTaskResult(id: number, type: 'result' | 'heatmap' | 'all' = 'result'): Promise<Blob> {
  return request.get(`/admin/tasks/${id}/download`, { params: { type }, responseType: 'blob' })
}

export function downloadAdminBatchResult(id: number): Promise<Blob> {
  return request.get(`/admin/tasks/${id}/download/batch`, { responseType: 'blob' })
}

export function downloadMultipleTasks(taskIds: number[]): Promise<Blob> {
  return request.post('/admin/tasks/download/batch', { taskIds }, { responseType: 'blob' })
}

export function getSystemStats(): Promise<{
  totalUsers: number
  totalTasks: number
  totalSingleTasks: number
  totalBatchTasks: number
  pendingTasks: number
  processingTasks: number
  completedTasks: number
  failedTasks: number
  modelUsage: { modelName: string; count: number }[]
}> {
  return request.get('/admin/stats')
}

// 标记相关 API
export function markDetail(taskId: number, detailId: number, remark?: string): Promise<null> {
  return request.post(`/admin/tasks/${taskId}/details/${detailId}/mark`, { remark })
}

export function unmarkDetail(taskId: number, detailId: number): Promise<null> {
  return request.delete(`/admin/tasks/${taskId}/details/${detailId}/mark`)
}

export function batchMarkTasks(taskIds: number[]): Promise<number> {
  return request.post('/admin/tasks/batch-mark', { taskIds })
}

export function getMarkedDetails(taskId: number): Promise<AdminTaskDetail[]> {
  return request.get(`/admin/tasks/${taskId}/marks`)
}

export function downloadMarkedResults(detailIds: number[]): Promise<Blob> {
  return request.post('/admin/marks/download', { detailIds }, { responseType: 'blob' })
}

export function getAllMarks(params?: QueryMarkParams): Promise<MarkListResponse> {
  return request.get('/admin/marks', { params })
}

// 模型管理 API
export function getModelList(params?: QueryModelParams): Promise<ModelListResponse> {
  return request.get('/admin/models', { params })
}

export function createModel(data: Omit<AdminModelInfo, 'id' | 'createdAt' | 'updatedAt'>): Promise<AdminModelInfo> {
  return request.post('/admin/models', data)
}

export function updateModel(id: number, data: Omit<AdminModelInfo, 'id' | 'createdAt' | 'updatedAt'>): Promise<AdminModelInfo> {
  return request.put(`/admin/models/${id}`, data)
}

export function deleteModel(id: number): Promise<null> {
  return request.delete(`/admin/models/${id}`)
}

// 管理员管理 API
export function getAdminList(params?: QueryAdminParams): Promise<AdminListResponse> {
  return request.get('/admin/adminlist', { params })
}

export function createAdmin(data: { name: string; email: string; password: string }): Promise<AdminUserInfo> {
  return request.post('/admin/createadmin', data)
}

export function deleteAdmin(id: string): Promise<null> {
  return request.delete(`/admin/deleteadmin/${id}`)
}
