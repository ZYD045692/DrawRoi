import type { PaginatedData } from './commonModel'

/**
 * 用户信息（管理员视角）
 */
export interface AdminUserInfo {
  id: string
  name: string
  firstName: string
  lastName: string
  email: string
  avatar?: string
  createdAt: string
  taskCount: number
}

/**
 * 任务信息（管理员视角）
 */
export interface AdminTaskInfo {
  id: number
  userId: string
  userName: string
  userEmail: string
  name: string
  taskType: 'single' | 'batch'
  model: string
  status: number
  totalCount: number
  processedCount: number
  createdAt: string
  completedAt?: string
}

/**
 * 任务详情记录
 */
export interface AdminTaskDetail {
  id: number
  taskId: number
  name: string
  optImageUrl: string
  sarImageUrl: string
  resultUrl?: string
  resultHeatmapUrl?: string
  status: number
  errorMessage?: string
  isMarked?: boolean
}

/**
 * 查询用户列表参数
 */
export interface QueryUserParams {
  page?: number
  pageSize?: number
  keyword?: string
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
}

/**
 * 查询任务列表参数
 */
export interface QueryTaskParams {
  page?: number
  pageSize?: number
  userId?: string
  taskType?: 'all' | 'single' | 'batch'
  status?: number
  keyword?: string
  id?: number
  modelName?: string
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
}

/**
 * 用户列表响应
 */
export type UserListResponse = PaginatedData<AdminUserInfo>

/**
 * 模型信息（管理员视角）
 */
export interface AdminModelInfo {
  id: number
  name: string
  description?: string
  status: number
  batchSize?: number
  endpointUrl?: string
  createdAt?: string
  updatedAt?: string
}

/**
 * 查询模型列表参数
 */
export interface QueryModelParams {
  page?: number
  pageSize?: number
  keyword?: string
}

/**
 * 任务列表响应
 */
export type TaskListResponse = PaginatedData<AdminTaskInfo>

/**
 * 模型列表响应
 */
export type ModelListResponse = PaginatedData<AdminModelInfo>

/**
 * 标记信息
 */
export interface MarkedItemVo {
  markId: number
  detailId: number
  taskId: number
  taskName: string
  userName: string
  detailName: string
  optImageUrl: string
  sarImageUrl: string
  resultUrl?: string
  resultHeatmapUrl?: string
  remark?: string
  modelName?: string
  createdAt: string
}

/**
 * 查询标记列表参数
 */
export interface QueryMarkParams {
  page?: number
  pageSize?: number
  taskName?: string
  modelName?: string
}

/**
 * 标记列表响应
 */
export type MarkListResponse = PaginatedData<MarkedItemVo>

/**
 * 管理员信息
 */
export interface AdminManagerInfo {
  id: string
  name: string
  email: string
  avatar?: string
  role: number
  createdAt: string
}

/**
 * 查询管理员列表参数
 */
export interface QueryAdminParams {
  page?: number
  pageSize?: number
  keyword?: string
}

/**
 * 管理员列表响应
 */
export type AdminListResponse = PaginatedData<AdminManagerInfo>
