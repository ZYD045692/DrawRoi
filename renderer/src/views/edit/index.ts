/**
 * 编辑视图类型导出
 */
export * from '@/api/model/editTaskModel'
import type { EditTask } from '@/api/model/editTaskModel'
import { mockEditTaskData } from '@/mock/editTaskData'

export function getEditTask(): EditTask[] {
  return mockEditTaskData
}

// 导出统一的下载处理函数
export {
  downloadFile,
  handleSingleDownload,
  handleBatchDownload,
  handleDownload,
} from '@/utils/download'
