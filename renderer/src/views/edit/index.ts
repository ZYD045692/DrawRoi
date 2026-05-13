/**
 * 编辑视图类型导出
 */
export * from '@/api/model/editTaskModel'

// 导出统一的下载处理函数
export {
  downloadFile,
  handleSingleDownload,
  handleBatchDownload,
  handleDownload,
} from '@/utils/download'
