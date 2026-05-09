<template>
  <MainContainer>
    <div class="page-header">
      <h1 class="page-title">{{ t('editPage.title') }}</h1>
      <p class="page-subtitle">{{ t('editPage.subtitle') }}</p>
    </div>
    <div class="page-content">
      <ModelSetting v-model:optImagePreview="optImagePreview" v-model:sarImagePreview="sarImagePreview"
        v-model:selectedModel="selectedModel" v-model:optFile="optFile" v-model:sarFile="sarFile"
        :modelList="modelList" @detect="handleDetect" />
      <TaskHistory ref="taskRef" :taskList="taskList" @fullscreen="handleFullscreen" @delete="handleDelete" @view-all="handleViewAll" :onDownload="handleDownload" />
    </div>

    <!-- 编辑详情弹窗 (EditDetailDialog) -->
    <EditDetailDialog v-model="previewVisible" :task="currentPreviewTask" :onDownload="handleDownload" />
  </MainContainer>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, onActivated, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import MainContainer from '@/components/MainContainer.vue'
import ModelSetting from '@/views/edit/ModelSetting.vue'
import TaskHistory from '@/views/edit/TaskHistory.vue'
import EditDetailDialog from '@/components/EditDetailDialog.vue'
import type { EditTask } from './index'
import { handleDownload as unifiedDownload } from './index'
import type { BatchEditTask } from '@/api/model/editTaskModel'
import type { EditModel } from '@/api/model/editModel'
import { getModelList, createSingleTask, getTaskList, deleteTask, getTaskDetail } from '@/api/service'
import { connectTaskWebSocket } from '@/utils/taskWebSocket'
import { useMessage } from '@/utils/message'
import { useAuthStore } from '@/stores/auth'
import { consoleLogger } from '@/utils/console'

const msg = useMessage()
const authStore = useAuthStore()
const router = useRouter()
const { t } = useI18n()

const selectedModel = ref('Max')
const taskRef = ref<InstanceType<typeof TaskHistory> | null>(null)

// Image previews and raw files
const optImagePreview = ref<string>('')
const sarImagePreview = ref<string>('')
const optFile = ref<File | undefined>(undefined)
const sarFile = ref<File | undefined>(undefined)
const taskList = ref<EditTask[]>([])
const modelList = ref<EditModel[]>([])

const previewVisible = ref(false)
const currentPreviewTask = ref<EditTask | null>(null)

// WebSocket 连接管理
const wsCleanups = ref<Map<number, () => void>>(new Map())

const handleFullscreen = (task: EditTask) => {
  currentPreviewTask.value = task
  previewVisible.value = true
}

const handleViewAll = () => {
  router.push('/task-history')
}

const handleDownload = (task: EditTask | BatchEditTask) => {
  unifiedDownload(task)
}

const handleDelete = async (id: number) => {
  try {
    await deleteTask(id)
    const taskName = taskList.value.find(t => t.id === id)?.name || `#${id}`
    consoleLogger.warn('Task', '删除:', taskName)
    taskList.value = taskList.value.filter(t => t.id !== id)
    stopWs(id)
    msg.success('删除成功')
  } catch (error) {
    msg.error(error instanceof Error ? error.message : '删除失败')
  }
}

// 更新列表中的任务状态
const updateTaskInList = (taskId: number, updates: Partial<EditTask>) => {
  const index = taskList.value.findIndex(t => t.id === taskId)
  if (index !== -1) {
    taskList.value[index] = { ...taskList.value[index], ...updates } as EditTask
  }
}

// 启动单个任务的 WebSocket 连接
const startWs = (taskId: number) => {
  if (wsCleanups.value.has(taskId)) return

  const cleanup = connectTaskWebSocket(taskId, {
    onStatus(status) {
      if (status.status === 2 || status.status === 3) {
        wsCleanups.value.delete(taskId)
        getTaskDetail(taskId).then(detail => {
          updateTaskInList(taskId, detail as EditTask)
        })
        if (status.status === 2) {
          msg.success('检测任务完成')
        }
      }
    },
  })

  wsCleanups.value.set(taskId, cleanup)
}

// 停止单个任务的 WebSocket 连接
const stopWs = (taskId: number) => {
  const cleanup = wsCleanups.value.get(taskId)
  if (cleanup) {
    cleanup()
    wsCleanups.value.delete(taskId)
  }
}

const handleDetect = async () => {
  if (!authStore.getIsLoggedIn) {
    msg.warning('请先登录')
    return
  }
  if (!optFile.value || !sarFile.value) {
    msg.warning('请上传 OPT 和 SAR 图像')
    return
  }

  try {
    const task = await createSingleTask({
      name: optFile.value.name.replace(/\.[^/.]+$/, '') || 'untitled',
      model: selectedModel.value,
      opt_image: optFile.value,
      sar_image: sarFile.value,
    })

    if (!taskList.value) {
      taskList.value = []
    }
    taskList.value.unshift(task)
    taskRef.value?.scrollToTop()

    // 启动 WebSocket 监听任务进度
    if (task.id) {
      startWs(task.id)
    }

    // 清空已上传文件，方便下次上传
    optImagePreview.value = ''
    sarImagePreview.value = ''
    optFile.value = undefined
    sarFile.value = undefined

    consoleLogger.info('Task', '创建任务:', task.name)
    msg.success('任务创建成功')
  } catch (error) {
    msg.error(error instanceof Error ? error.message : '创建检测任务失败')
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

  try {
    const res = await getTaskList({ page: 1, pageSize: 20, taskType: 'single' })
    taskList.value = (res.list ?? []) as EditTask[]
    taskList.value.forEach(task => {
      if (task.status === 0 || task.status === 1) {
        startWs(task.id)
      }
    })
  } catch {
    taskList.value = []
  }
}

onMounted(() => { loadData() })
onActivated(() => { loadData() })
watch(() => authStore.getIsLoggedIn, (val) => { if (val) loadData() })

onUnmounted(() => {
  wsCleanups.value.forEach(cleanup => cleanup())
  wsCleanups.value.clear()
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
  /* looks like a serif font in the image */
  font-size: 56px;
  font-weight: 500;
  margin: 0 0 16px 0;
  letter-spacing: 2px;
  /* 文字渐变颜色核心代码 */
  background-image: var(--main-content-title-color);
  -webkit-background-clip: text;
  /* 背景只裁剪到文字区域 */
  background-clip: text;
  /* 标准属性 */
  color: transparent;
  /* 文字本身设为透明，透出背景渐变 */
  -webkit-text-fill-color: transparent;
  /* 兼容 Safari */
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

.tech-btn.ghost:hover {
  border-color: #fff;
  color: #fff;
}
</style>
