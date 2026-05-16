<template>
  <MainContainer>
    <div class="page-header">
      <h1 class="page-title">{{ t('batch-edit') }}</h1>
      <p class="page-subtitle">{{ t('batchEdit.subtitle') }}</p>
    </div>
    <div class="page-content">
      <!-- 渲染左侧设置面板 -->
      <BatchEditModelSetting v-model:selectedModel="selectedModel" v-model:zipFile="zipFile"
        :modelList="modelList" :filesCount="filePairs.length" :resultDetails="resultDetails"
        @files-selected="handleFilesSelected" @detect="handleDetect" />
      <!-- 渲染右侧进度面板 -->
      <Record :files="filePairs" :isProcessing="isProcessing" :progress="progress" :processedCount="processedCount"
        :fileStatuses="fileStatuses" :resultDetails="resultDetails" :taskId="currentTaskId"
        :onDownloadBatch="handleBatchDownload" />
    </div>
  </MainContainer>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, onActivated, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import MainContainer from '@/components/MainContainer.vue'
import BatchEditModelSetting from './BatchEditModelSetting.vue'
import Record from './Record.vue'
import type { FilePair } from '@/api/model/batchEditModel'
import type { EditModel } from '@/api/model/editModel'
import type { BaseRecord, BatchEditTask } from '@/api/model/editTaskModel'
import { getModelList, createBatchTask, getTaskDetail, downloadBatchResult } from '@/api/service'
import { connectTaskWebSocket } from '@/utils/taskWebSocket'
import { useMessage } from '@/utils/message'
import { useAuthStore } from '@/stores/auth'
import { consoleLogger } from '@/utils/console'

const msg = useMessage()
const authStore = useAuthStore()
const { t } = useI18n()

// 状态管理
const selectedModel = ref('Max')
const filePairs = ref<FilePair[]>([])
const zipFile = ref<File | undefined>(undefined)
const isProcessing = ref(false)
const progress = ref(0)
const processedCount = ref(0)
const fileStatuses = ref<Record<string, number>>({})
const modelList = ref<EditModel[]>([])
const currentTaskId = ref<number | null>(null)
const resultDetails = ref<BaseRecord[]>([])

let wsCleanup: (() => void) | null = null

/**
 * 处理文件选择回调
 * @param selectedPairs 选择的文件对列表
 */
const handleFilesSelected = (selectedPairs: FilePair[]) => {
  filePairs.value = selectedPairs
  progress.value = 0
  processedCount.value = 0
  fileStatuses.value = {}
  resultDetails.value = []
  currentTaskId.value = null
  if (wsCleanup) {
    wsCleanup()
    wsCleanup = null
  }
  selectedPairs.forEach(pair => {
    fileStatuses.value[pair.name] = 0 // pending
  })
}

/**
 * 触发批量检测
 */
const handleDetect = async () => {
  if (!authStore.getIsLoggedIn) {
    msg.warning('请先登录')
    return
  }
  if (!zipFile.value || isProcessing.value) {
    msg.warning('请上传 ZIP 压缩包')
    return
  }
  if (filePairs.value.length === 0) {
    msg.warning('ZIP 内没有有效的文件对')
    return
  }
  try {
    isProcessing.value = true
    const task = await createBatchTask({
      name: zipFile.value.name.replace(/\.[^/.]+$/, '') || 'batch_task',
      model: selectedModel.value,
      zip_file: zipFile.value,
    })
    currentTaskId.value = task.id
    consoleLogger.info('Task', '创建任务:', task.name)
    msg.success('批量任务创建成功')
    startWs(task.id)
  } catch (error) {
    msg.error(error instanceof Error ? error.message : '创建批量任务失败')
    isProcessing.value = false
  }
}

/**
 * WebSocket 监听任务状态
 */
const startWs = (taskId: number) => {
  if (wsCleanup) wsCleanup()

  wsCleanup = connectTaskWebSocket(taskId, {
    onStatus(status) {
      progress.value = status.progress
      processedCount.value = status.processedCount

      if (status.status === 2) {
        if (wsCleanup) {
          wsCleanup()
          wsCleanup = null
        }
        isProcessing.value = false

        getTaskDetail(taskId).then(detail => {
          const batch = detail as BatchEditTask
          if (batch.details) {
            resultDetails.value = batch.details
            batch.details.forEach(item => {
              if (item.name) {
                fileStatuses.value[item.name] = item.status
              }
            })
          }
        })
        msg.success('批量检测完成')
      }
    },
  })
}

/**
 * 下载批量结果 ZIP
 */
const handleBatchDownload = async () => {
  if (!currentTaskId.value) {
    msg.warning('暂无任务可下载')
    return
  }
  try {
    const blob = await downloadBatchResult(currentTaskId.value)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `batch_results_${currentTaskId.value}.zip`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch (error) {
    msg.error(error instanceof Error ? error.message : '下载失败')
  }
}

const loadData = async () => {
  if (!authStore.getIsLoggedIn) return
  try {
    modelList.value = await getModelList()
    if (modelList.value.length > 0) {
      selectedModel.value = modelList.value[0]!.name
    }
  } catch {
    modelList.value = []
  }
}

onMounted(() => { loadData() })
onActivated(() => { loadData() })
watch(() => authStore.getIsLoggedIn, (val) => { if (val) loadData() })

onUnmounted(() => {
  wsCleanup?.()
})
</script>

<style scoped>
.page-header {
  text-align: center;
  margin-bottom: 32px;
  font-family: var(--navbar-font-family);
}

.page-title {
  font-family: source-han-serif, serif;
  font-size: 56px;
  font-weight: 500;
  margin: 0 0 16px 0;
  letter-spacing: 2px;
  background-image: var(--main-content-title-color);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
}

.page-subtitle {
  font-size: 20px;
  color: var(--main-content-subtitle-color);
  margin: 0;
}

.page-content {
  display: flex;
  width: 90%;
  gap: 60px;
  align-items: flex-start;
}
</style>
