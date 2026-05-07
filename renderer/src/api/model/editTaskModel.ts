/**
 * 基础记录接口
 */
export interface BaseRecord {
  id: number
  name: string
  date: string
  image1: string
  image2: string
  result: string
  resultHeatmap: string
  status: number // 0=待处理, 1=处理中, 2=已完成, 3=失败
}

/**
 * 单条编辑任务接口
 */
export interface EditTask extends BaseRecord {
  model: string
  taskType: 'single'
}

/**
 * 批量编辑任务接口
 */
export interface BatchEditTask {
  id: number
  name: string
  taskType: 'batch'
  date: string
  model: string
  count: number
  status: number // 0=待处理, 1=处理中, 2=已完成, 3=失败
  details?: BaseRecord[]
}

/**
 * 任务状态轮询响应
 */
export interface TaskStatusResponse {
  id: number
  status: number
  processedCount: number
  totalCount: number
  progress: number // 0-100
}

/**
 * 查询任务历史列表参数
 */
export interface QueryTaskParams {
  page?: number
  pageSize?: number
  taskType?: 'all' | 'single' | 'batch'
  status?: number
  keyword?: string
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
}

/**
 * 创建单图检测任务参数
 */
export interface CreateSingleTaskParams {
  name: string
  model: string
  opt_image: File
  sar_image: File
}

/**
 * 创建批量检测任务参数
 */
export interface CreateBatchTaskParams {
  name: string
  model: string
  zip_file: File
}
