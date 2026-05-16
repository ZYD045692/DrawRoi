<template>
  <div class="batch-dashboard">
    <!-- 顶部状态栏：极简指令风格 -->
    <div class="status-bar">
      <div class="status-item">
        <span class="label">{{ t('batchEdit.total') }}</span>
        <span class="value">{{ files.length }}</span>
      </div>
      <div class="status-divider">|</div>
      <div class="status-item">
        <span class="label">{{ t('batchEdit.done') }}</span>
        <span class="value highlight">{{ processedCount }}</span>
      </div>
      <div class="status-divider">|</div>
      <div class="status-item">
        <span class="label">{{ t('batchEdit.progress') }}</span>
        <span class="value">{{ files.length > 0 ? progress + '%' : '--' }}</span>
      </div>
      <div class="status-divider">|</div>
      <div class="status-item">
        <span class="label">{{ t('batchEdit.status') }}</span>
        <span class="value" :class="{ 'blink-white': isProcessing }">
          {{ isProcessing ? t('batchEdit.processing') : (files.length > 0 ? (progress === 100 ? t('batchEdit.completed')
            : t('batchEdit.idle')) : '--') }}
        </span>
      </div>
      <!-- 批量导出按钮 -->
      <div class="status-actions">
        <button class="export-btn" :disabled="processedCount === 0 || isZipping" @click="handleDownloadAll">
          <el-icon v-if="isZipping" class="is-loading">
            <Loading />
          </el-icon>
          <el-icon v-else>
            <Download />
          </el-icon>
          {{ isZipping ? t('batchEdit.zipping') : t('batchEdit.downloadAll') }}
        </button>
      </div>
    </div>

    <!-- 巡检面板：悬停查看详情 -->
    <div class="inspection-panel">
      <div class="preview-box" :class="{ 'has-content': hoveredPair }">
        <template v-if="hoveredPair">
          <div class="image-wrapper">
            <el-image class="main-preview" :src="hoveredUrl" fit="contain" />
            <div class="image-actions" v-if="(fileStatuses[hoveredPair.name] ?? 0) === 2">
              <button class="img-btn" @click="openPreview">
                <el-icon>
                  <FullScreen />
                </el-icon>
              </button>
              <button class="img-btn" @click="handleDownloadSingle(hoveredPair)">
                <el-icon>
                  <Download />
                </el-icon>
              </button>
            </div>
          </div>
          <div class="file-overlay">
            <span class="label">{{ t('batchEdit.file') }}:</span>
            <span class="name">{{ hoveredPair.name }}</span>
            <span class="status-tag" :class="statusClass(fileStatuses[hoveredPair.name] ?? 0)">
              {{ statusText(fileStatuses[hoveredPair.name] ?? 0) }}
            </span>
          </div>
        </template>
        <template v-else>
          <div class="empty-state-container">
            <el-empty :description="t('batchEdit.emptySelect')" :image-size="100" />
          </div>
        </template>
      </div>

      <!-- 数字矩阵网格 -->
      <div class="matrix-container">
        <div v-if="files.length > 0" class="matrix-grid" :style="gridStyle">
          <div v-for="pair in files" :key="pair.name" class="matrix-cell"
            :class="[cellClass(fileStatuses[pair.name] ?? 0), { active: hoveredPair?.name === pair.name }]"
            @mouseenter="handleHover(pair)" @mouseleave="handleLeave">
            <div class="cell-inner"></div>
          </div>
        </div>
        <div v-else class="matrix-placeholder">
          <div class="placeholder-grid"></div>
        </div>
      </div>
    </div>
  </div>

  <EditDetailDialog v-model="previewVisible" :task="previewTask" :onDownload="handlePreviewDownload" />
</template>

<script setup lang="ts">
import { computed, ref, onUnmounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { Download, Loading, FullScreen } from '@element-plus/icons-vue'
import type { FilePair } from '@/api/model/batchEditModel'
import type { BaseRecord, EditTask } from '@/api/model/editTaskModel'
import { consoleLogger } from '@/utils/console'
import { useMessage } from '@/utils/message'
import { downloadFile } from '@/utils/download'
import EditDetailDialog from '@/components/EditDetailDialog.vue'

const msg = useMessage()
const { t } = useI18n()

const props = defineProps<{
  files: FilePair[]
  isProcessing: boolean
  progress: number
  processedCount: number
  fileStatuses: Record<string, number>
  resultDetails?: BaseRecord[]
  taskId?: number | null
  onDownloadBatch?: () => Promise<void>
}>()

// 悬停状态管理
const hoveredPair = ref<FilePair | null>(null)
const hoveredUrl = ref<string>('')
const isZipping = ref(false)
const previewVisible = ref(false)
const previewTask = ref<EditTask | null>(null)

const handleHover = (pair: FilePair) => {
  if (hoveredUrl.value && hoveredUrl.value.startsWith('blob:')) {
    URL.revokeObjectURL(hoveredUrl.value)
  }

  hoveredPair.value = pair
  const resultItem = props.resultDetails?.find(d => d.name === pair.name)

  // 优先显示结果图，否则显示本地原图
  if (resultItem?.result) {
    hoveredUrl.value = resultItem.result
  } else {
    hoveredUrl.value = URL.createObjectURL(pair.fileA)
  }
}

const handleLeave = () => {
  // hoveredPair.value = null
}

/**
 * 下载单个文件的结果图
 */
const handleDownloadSingle = (pair: FilePair) => {
  const item = props.resultDetails?.find(d => d.name === pair.name)
  if (!item?.result) {
    msg.warning('结果尚未生成')
    return
  }
  downloadFile(item.result, item.name.replace(/\.[^.]+$/, '') + '.png')
}

/**
 * 批量下载所有完成的任务（从后端下载 ZIP）
 */
const handleDownloadAll = async () => {
  if (props.processedCount === 0 || !props.taskId) {
    msg.warning('暂无完成的任务可下载')
    return
  }
  if (!props.onDownloadBatch) {
    msg.warning('下载功能未配置')
    return
  }
  isZipping.value = true
  try {
    await props.onDownloadBatch()
  } catch (error) {
    consoleLogger.error('Download', '批量下载失败', error)
  } finally {
    isZipping.value = false
  }
}

/**
 * 打开单项预览弹窗（复用 EditDetailDialog）
 */
const openPreview = () => {
  if (!hoveredPair.value) return
  const item = props.resultDetails?.find(d => d.name === hoveredPair.value!.name)
  if (!item) return
  previewTask.value = { ...item, model: '', taskType: 'single' } as EditTask
  previewVisible.value = true
}

/**
 * 预览弹窗下载：直接下载 result 图片 URL，跳过 API（batch detail ID 不是 Task ID）
 */
const handlePreviewDownload = (task: EditTask) => {
  if (task.result) downloadFile(task.result, task.name.replace(/\.[^.]+$/, '') + '.png')
}

// 清理 URL 资源
onUnmounted(() => {
  if (hoveredUrl.value && hoveredUrl.value.startsWith('blob:')) URL.revokeObjectURL(hoveredUrl.value)
})

// 监听文件列表变化，重置悬停
watch(() => props.files, () => {
  hoveredPair.value = null
})

// 检测完成后自动选中第一张结果预览
watch(() => props.resultDetails, (details) => {
  if (details && details.length > 0 && props.files.length > 0) {
    const first = props.files[0]
    if (first) handleHover(first)
  }
}, { immediate: true })

// 样式工具
const statusClass = (status: number) => {
  if (status === 2) return 'success'
  if (status === 1) return 'processing'
  return 'pending'
}

const statusText = (status: number) => {
  if (status === 2) return t('batchEdit.completed')
  if (status === 1) return t('batchEdit.processing')
  return t('batchEdit.idle')
}

const cellClass = (status: number) => {
  if (status === 2) return 'cell-success'
  if (status === 1) return 'cell-processing'
  return 'cell-pending'
}

// 动态计算网格列数，适应不同数量
const gridStyle = computed(() => {
  const count = props.files.length
  let cols = 20
  if (count > 500) cols = 40
  if (count > 1000) cols = 60
  return {
    gridTemplateColumns: `repeat(${cols}, 1fr)`
  }
})
</script>

<style scoped>
.batch-dashboard {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 24px;
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  color: var(--muted-white);
}

.status-bar {
  background-color: rgba(0, 0, 0, 0.4);
  padding: 12px 24px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  display: flex;
  gap: 20px;
  align-items: center;
  font-size: 14px;
  letter-spacing: 1px;
}

.status-item {
  display: flex;
  gap: 8px;
}

.status-item .label {
  color: var(--muted-grey);
}

.status-item .value {
  color: var(--muted-white);
  font-weight: 600;
}

.status-item .highlight {
  color: var(--muted-white);
  text-shadow: 0 0 8px rgba(255, 255, 255, 0.5);
}

.status-divider {
  color: rgba(255, 255, 255, 0.1);
}

.status-actions {
  margin-left: auto;
}

.export-btn {
  background: var(--muted-white);
  color: #000;
  border: none;
  padding: 6px 16px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
}

.export-btn:hover:not(:disabled) {
  background: #fff;
  transform: translateY(-1px);
  box-shadow: 0 0 15px rgba(255, 255, 255, 0.4);
}

.export-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.inspection-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
  flex: 1;
}

.preview-box {
  width: 100%;
  height: 240px;
  background-color: rgba(20, 20, 20, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  position: relative;
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;
}

.preview-box.has-content {
  border-color: rgba(255, 255, 255, 0.3);
  box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.5);
}

.main-preview {
  width: 100%;
  height: 100%;
}

.image-wrapper {
  height: 100%;
  aspect-ratio: 1;
  position: relative;
  flex-shrink: 0;
  overflow: hidden;
  border-radius: 4px;
}

.image-actions {
  position: absolute;
  bottom: 8px;
  left: 8px;
  right: 8px;
  display: flex;
  justify-content: space-between;
  opacity: 0;
  transition: opacity 0.2s;
  z-index: 1;
}

.preview-box:hover .image-actions {
  opacity: 1;
}

.img-btn {
  background-color: rgba(0, 0, 0, 0.6);
  color: var(--muted-grey);
  border: none;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s;
}

.img-btn:hover {
  background-color: rgba(0, 0, 0, 0.8);
  color: var(--muted-white);
}

.file-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 12px 24px;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.8), transparent);
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
}

.file-overlay .label {
  color: var(--muted-grey);
}

.file-overlay .name {
  color: var(--muted-white);
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status-tag {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 800;
}

.status-tag.success {
  background-color: rgba(255, 255, 255, 0.1);
  color: var(--muted-white);
}

.status-tag.processing {
  background-color: rgba(255, 255, 255, 0.05);
  color: var(--muted-white);
  animation: pulse-border 1.5s infinite;
}

.status-tag.pending {
  color: var(--muted-grey);
}

.matrix-container {
  height: 300px;
  background-color: rgba(0, 0, 0, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  padding: 16px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  caret-color: transparent;
}

.matrix-placeholder {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0.1;
  background-image: radial-gradient(circle, rgba(255, 255, 255, 0.1) 1px, transparent 1px);
  background-size: 20px 20px;
}

.matrix-container::-webkit-scrollbar {
  width: 4px;
}

.matrix-container::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}

.matrix-grid {
  display: grid;
  gap: 6px;
  width: 100%;
}

.matrix-cell {
  aspect-ratio: 1;
  background-color: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 2px;
  transition: all 0.2s;
  cursor: pointer;
  position: relative;
}

.matrix-cell:hover,
.matrix-cell.active {
  border-color: var(--muted-white);
  background-color: rgba(255, 255, 255, 0.1);
  transform: scale(1.2);
  z-index: 10;
  box-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
}

.cell-inner {
  width: 100%;
  height: 100%;
}

.cell-success {
  background-color: rgba(255, 255, 255, 0.8);
  border-color: var(--muted-white);
  box-shadow: 0 0 8px rgba(255, 255, 255, 0.4);
}

.cell-processing {
  background-color: rgba(255, 255, 255, 0.2);
  animation: cell-process 1s infinite alternate;
}

@keyframes cell-process {
  from {
    opacity: 0.3;
  }
  to {
    opacity: 1;
    background-color: var(--muted-white);
  }
}

@keyframes blink-white {
  from {
    opacity: 0.5;
  }
  to {
    opacity: 1;
    color: var(--muted-white);
  }
}

.blink-white {
  animation: blink-white 1s infinite alternate;
}

.empty-state-container {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  height: 100%;
}

:deep(.el-empty__description p) {
  color: var(--muted-grey) !important;
  font-size: 14px;
}

:deep(.el-empty__image svg) {
  opacity: 0.5;
}
</style>
