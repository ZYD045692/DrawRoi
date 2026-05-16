import JSZip from 'jszip'
import type { EditTask, BatchEditTask } from '@/api/model/editTaskModel'
import { downloadTaskResult, downloadBatchResult } from '@/api/service/taskService'
import { consoleLogger } from './console'

/**
 * 通过 URL 直接下载文件
 */
export const downloadFile = async (url: string, filename?: string) => {
  if (!url) {
    consoleLogger.error('Download', '下载失败: URL为空')
    return
  }

  try {
    consoleLogger.info('Download', '开始下载:', url)
    const response = await fetch(url)
    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`)

    const blob = await response.blob()
    const blobUrl = window.URL.createObjectURL(blob)

    const link = document.createElement('a')
    link.href = blobUrl

    const derivedFilename =
      filename || url.split('/').pop()?.split('?')[0] || `result_${Date.now()}.png`
    link.setAttribute('download', derivedFilename)

    document.body.appendChild(link)
    link.click()

    // Cleanup
    document.body.removeChild(link)
    window.URL.revokeObjectURL(blobUrl)
    consoleLogger.success('Download', '下载成功:', derivedFilename)
  } catch (error) {
    consoleLogger.warn('Download', '回退到直链下载', error)

    // Fallback to simple anchor click if fetch fails (e.g. CORS)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename || '')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }
}

/**
 * Download multiple files as a ZIP archive.
 */
export const downloadZip = async (
  files: { folder: string; filename: string; url: string }[],
  zipName: string,
) => {
  const zip = new JSZip()

  const promises = files.map(async (file) => {
    try {
      const response = await fetch(file.url)
      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`)
      const blob = await response.blob()
      zip.folder(file.folder)?.file(file.filename, blob)
    } catch (error) {
      consoleLogger.error('Download', '下载失败:', error)
    }
  })

  await Promise.all(promises)

  const content = await zip.generateAsync({ type: 'blob' })
  const blobUrl = window.URL.createObjectURL(content)

  const link = document.createElement('a')
  link.href = blobUrl
  link.setAttribute('download', zipName.endsWith('.zip') ? zipName : `${zipName}.zip`)

  document.body.appendChild(link)
  link.click()

  document.body.removeChild(link)
  window.URL.revokeObjectURL(blobUrl)
}

/**
 * 触发 Blob 下载
 */
const downloadBlob = (blob: Blob, filename: string) => {
  const blobUrl = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = blobUrl
  link.setAttribute('download', filename)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(blobUrl)
}

/**
 * Handle single task results download
 * 优先通过后端 API 下载，失败则回退到直接 URL 下载
 */
const toPngName = (name: string) => name.replace(/\.[^.]+$/, '') + '.png'

export const handleSingleDownload = async (task: EditTask) => {
  try {
    const blob = await downloadTaskResult(task.id, 'result')
    const filename = task.name ? toPngName(task.name) : `result_${task.id}.png`
    downloadBlob(blob, filename)
  } catch {
    // 后端下载失败时回退到 URL 直链下载
    if (task.result) {
      const filename = task.name ? toPngName(task.name) : `result_${task.id}.png`
      downloadFile(task.result, filename)
    }
  }
}

/**
 * Handle batch task results download (.zip)
 * 优先通过后端 API 下载，失败则回退到前端 ZIP 打包
 */
export const handleBatchDownload = async (task: BatchEditTask) => {
  try {
    const blob = await downloadBatchResult(task.id)
    const filename = task.name ? `${task.name}_result.zip` : `batch_${task.id}_result.zip`
    downloadBlob(blob, filename)
  } catch {
    // 后端下载失败时回退到前端打包下载
    const data = task.details?.length ? task.details : []
    const files = data.flatMap((item) => [
      {
        folder: 'result',
        filename: `${item.name}.png`,
        url: item.result,
      },
      {
        folder: 'resultHeatmap',
        filename: `${item.name}.png`,
        url: item.resultHeatmap,
      },
    ])
    downloadZip(files, task.name ? `${task.name}_result` : `batch_${task.id}_result`)
  }
}

/**
 * Unified task download entry point
 */
export const handleDownload = (task: EditTask | BatchEditTask) => {
  if (task.taskType === 'batch') {
    handleBatchDownload(task as BatchEditTask)
  } else {
    handleSingleDownload(task as EditTask)
  }
}
