/**
 * 后端统一响应包装类型
 */
export interface ApiResponse<T> {
  code: number
  message: string
  data: T
  timestamp: number
}

/**
 * 分页响应数据
 */
export interface PaginatedData<T> {
  list: T[]
  pagination: {
    page: number
    pageSize: number
    total: number
    totalPages: number
  }
}

/**
 * 任务状态枚举
 * 0=待处理, 1=处理中, 2=已完成, 3=失败
 */
export enum TaskStatus {
  Pending = 0,
  Processing = 1,
  Completed = 2,
  Failed = 3,
}

/**
 * 模型状态枚举
 * 0=下线, 1=在线
 */
export enum ModelStatus {
  Offline = 0,
  Online = 1,
}

/**
 * API Key 状态枚举
 * 0=禁用, 1=启用
 */
export enum ApiKeyStatus {
  Disabled = 0,
  Enabled = 1,
}
