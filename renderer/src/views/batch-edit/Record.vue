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
          <el-image class="main-preview" :src="hoveredUrl" fit="contain" :preview-src-list="[hoveredUrl]"
            :teleported="true" />
          <div class="file-overlay">
            <span class="label">{{ t('batchEdit.file') }}:</span>
            <span class="name">{{ hoveredPair.name }}</span>
            <span class="status-tag" :class="statusClass(fileStatuses[hoveredPair.name] ?? 0)">
              {{ statusText(fileStatuses[hoveredPair.name] ?? 0) }}
            </span>
            <!-- 单个下载按钮 -->
            <button v-if="fileStatuses[hoveredPair.name] === 2" class="download-icon-btn"
              @click="handleDownloadSingle(hoveredPair)" :title="t('batchEdit.download')">
              <el-icon>
                <Download />
              </el-icon>
            </button>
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
</template>

<script setup lang="ts">
import { computed, ref, onUnmounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { Download, Loading } from '@element-plus/icons-vue'
import type { FilePair } from '@/api/model/batchEditModel'
import type { BaseRecord } from '@/api/model/editTaskModel'
import { consoleLogger } from '@/utils/console'
import { useMessage } from '@/utils/message'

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

const handleHover = (pair: FilePair) => {
  hoveredPair.value = pair
  if (hoveredUrl.value) URL.revokeObjectURL(hoveredUrl.value)

  // 优先显示后端返回的结果图，否则显示本地原图
  const resultItem = props.resultDetails?.find(d => d.name === pair.name)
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
  const resultItem = props.resultDetails?.find(d => d.name === pair.name)
  const url = resultItem?.result
  if (!url) {
    msg.warning('结果尚未生成')
    return
  }
  const a = document.createElement('a')
  a.href = url
  a.download = `result_${pair.name}`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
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

// 清理 URL 资源
onUnmounted(() => {
  if (hoveredUrl.value) URL.revokeObjectURL(hoveredUrl.value)
})

// 监听文件列表变化，重置悬停
watch(() => props.files, () => {
  hoveredPair.value = null
})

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
  /* 强制使用科技感等宽字体 */
  color: var(--muted-white);
}

/* 顶部状态栏：数字指令感 */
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

/* 巡检面板 */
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
  padding: 10px;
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

.download-icon-btn {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: var(--muted-white);
  width: 28px;
  height: 28px;
  border-radius: 4px;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  margin-left: auto;
  transition: all 0.2s;
}

.download-icon-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: var(--muted-white);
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

/* 矩阵网格 */
.matrix-container {
  height: 300px;
  /* 进一步调小高度 */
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

/* 隐藏滚动条 */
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

/* 单元格状态颜色 */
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

@keyframes pulse-scale {
  0% {
    transform: scale(1);
    opacity: 0.5;
  }

  50% {
    transform: scale(1.2);
    opacity: 1;
  }

  100% {
    transform: scale(1);
    opacity: 0.5;
  }
}
</style>
