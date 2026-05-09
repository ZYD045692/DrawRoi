<template>
  <MainContainer>
    <div class="page-header">
      <h1 class="page-title">{{ t('task-history') }}</h1>
      <p class="page-subtitle">{{ t('taskHistoryPage.subtitle') }}</p>
    </div>

    <div class="page-content">
      <!-- 空状态容器现在移到网格下方或作为整体平铺 -->
      <!-- 滤镜选项卡 -->
      <div class="tabs-container">
        <div v-for="tab in tabs" :key="tab.value" class="tab-item" :class="{ active: currentTab === tab.value }"
          @click="currentTab = tab.value">
          {{ tab.label }}
        </div>
      </div>

      <!-- 任务网格 -->
      <div class="tasks-grid" v-if="tasks.length > 0">
        <transition-group name="list">
          <TaskHistory v-for="task in tasks" :key="task.id" :task="task" @fullscreen="handleFullscreen"
            @download="handleDownload" @download-batch="handleDownload" @view-details="handleViewDetails" @delete="handleDelete" />
        </transition-group>
      </div>

      <!-- 空状态 -->
      <div class="empty-state-container" v-else>
        <el-empty :description="t('taskHistoryPage.noRecords')" />
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[12, 24, 48]"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </div>

    <!-- 批量编辑详情弹窗 -->
    <BatchDetailDialog v-model="batchDetailVisible" :task="mappedBatchTask" :onDownload="handleDownload" />
    <!-- 编辑详情弹窗 -->
    <EditDetailDialog v-model="editDetailVisible" :task="mappedEditTask" :onDownload="handleDownload" />
  </MainContainer>
</template>
<script setup lang="ts">
import { ref, computed, onMounted, onActivated, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import MainContainer from '@/components/MainContainer.vue'
import TaskHistory from './TaskHistory.vue'
import BatchDetailDialog from '@/components/BatchDetailDialog.vue'
import EditDetailDialog from '@/components/EditDetailDialog.vue'
import type { EditTask, BatchEditTask } from '@/api/model/editTaskModel'
import { handleDownload as unifiedDownload } from './index'
import { getTaskList, deleteTask, getTaskDetail } from '@/api/service'
import { useMessage } from '@/utils/message'
import { useAuthStore } from '@/stores/auth'
import { consoleLogger } from '@/utils/console'

const msg = useMessage()
const authStore = useAuthStore()
const { t } = useI18n()

// 状态管理
const currentTab = ref<'single' | 'batch' | 'all'>('all')
const previewVisible = ref(false)
const previewUrl = ref('')
const batchDetailVisible = ref(false)
const editDetailVisible = ref(false)
const currentTask = ref<EditTask | BatchEditTask | null>(null)
const tasks = ref<(EditTask | BatchEditTask)[]>([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(6)
const total = ref(0)

// 数据集适配：如果是单次任务，直接返回或简单强转
const mappedEditTask = computed<EditTask | null>(() => {
  if (!currentTask.value || currentTask.value.taskType !== 'single') return null
  return currentTask.value as EditTask
})

const mappedBatchTask = computed<BatchEditTask | null>(() => {
  if (!currentTask.value || currentTask.value.taskType !== 'batch') return null
  return currentTask.value as BatchEditTask
})

// 选项卡配置
const tabs = computed<{ label: string; value: 'single' | 'batch' | 'all' }[]>(() => [
  { label: t('taskHistoryPage.tabs.all'), value: 'all' },
  { label: t('taskHistoryPage.tabs.single'), value: 'single' },
  { label: t('taskHistoryPage.tabs.batch'), value: 'batch' }
])

// 加载任务列表
const loadTasks = async () => {
  if (!authStore.getIsLoggedIn) return
  loading.value = true
  try {
    const res = await getTaskList({
      page: page.value,
      pageSize: pageSize.value,
      taskType: currentTab.value === 'all' ? undefined : currentTab.value,
    })
    tasks.value = res.list ?? []
    total.value = res.pagination?.total ?? 0
  } catch {
    tasks.value = []
  } finally {
    loading.value = false
  }
}

function handlePageChange(val: number) { page.value = val; loadTasks() }
function handleSizeChange(val: number) { page.value = 1; pageSize.value = val; loadTasks() }

onMounted(() => { loadTasks() })
onActivated(() => { loadTasks() })
watch(() => authStore.getIsLoggedIn, (val) => { if (val) loadTasks() })
watch(currentTab, () => { page.value = 1; loadTasks() })

// 交互处理
const handleFullscreen = (url: string) => {
  previewUrl.value = url
  previewVisible.value = true
}

// 统一下载处理
const handleDownload = (task: EditTask | BatchEditTask) => {
  unifiedDownload(task)
}

const handleViewDetails = async (task: EditTask | BatchEditTask) => {
  if (!authStore.getIsLoggedIn) { msg.warning('请先登录'); return }
  try {
    loading.value = true
    const detail = await getTaskDetail(task.id)
    currentTask.value = detail
    if (task.taskType === 'batch') {
      batchDetailVisible.value = true
    } else {
      editDetailVisible.value = true
    }
  } catch (error) {
    consoleLogger.error('Task', '获取任务详情失败', error)
    msg.error('获取任务详情失败')
  } finally {
    loading.value = false
  }
}

const handleDelete = async (id: number) => {
  if (!authStore.getIsLoggedIn) { msg.warning('请先登录'); return }
  try {
    await deleteTask(id)
    tasks.value = tasks.value.filter(t => t.id !== id)
    msg.success('删除成功')
  } catch (error) {
    msg.error(error instanceof Error ? error.message : '删除失败')
  }
}

</script>

<style scoped>
.page-header {
  text-align: center;
  margin-bottom: 40px;
  font-family: var(--navbar-font-family);
}

.page-title {
  font-family: 'Orbitron', source-han-serif, serif;
  font-size: 56px;
  font-weight: 700;
  margin: 0 0 16px 0;
  letter-spacing: 4px;
  background-image: var(--main-content-title-color);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
}

.page-subtitle {
  font-size: 18px;
  color: var(--muted-grey);
  margin: 0;
  opacity: 0.8;
}

.page-content {
  width: 90%;
  max-width: 1400px;
  margin: 0 auto;
}

/* Tabs Styles */
.tabs-container {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-bottom: 40px;
}

.tab-item {
  padding: 8px 24px;
  border-radius: 4px;
  background: hsl(240 10% 3.9%);
  border: 1px solid hsl(240 3.7% 15.9% / 0.8);
  color: var(--muted-grey);
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-size: 13px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
}

.tab-item:hover {
  background: hsl(240 3.7% 15.9% / 0.3);
  color: var(--muted-white);
  border-color: rgba(255, 255, 255, 0.2);
}

.tab-item.active {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border: 1px solid var(--muted-grey);
}

/* Grid Styles */
.tasks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 24px;
  padding-bottom: 60px;
}

/* Pagination */
.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: 0 0 60px;
}

.pagination-wrapper :deep(.el-pagination) {
  font-weight: 500;
}

.pagination-wrapper :deep(.el-pagination .el-pager li) {
  border-radius: 6px;
  margin: 0 2px;
}

.pagination-wrapper :deep(.el-pagination .el-pager li.is-active) {
  background: rgba(255, 255, 255, 0.15);
  border: 1px solid var(--muted-grey);
  color: #fff;
}

/* Empty State */
.empty-state-container {
  padding: 100px 0;
  display: flex;
  justify-content: center;
}

/* Transitions */
.list-enter-active,
.list-leave-active {
  transition: all 0.5s ease;
}

.list-enter-from,
.list-leave-to {
  opacity: 0;
  transform: translateY(20px);
}

/* Dialog Styles */
.fullscreen-preview {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #000;
}

.fullscreen-preview img {
  max-width: 95%;
  max-height: 95%;
  object-fit: contain;
  box-shadow: 0 0 40px rgba(0, 0, 0, 0.8);
}

:deep(.preview-dialog) {
  background: rgba(0, 0, 0, 0.95) !important;
}

:deep(.el-dialog__header) {
  padding: 0;
}

:deep(.el-dialog__headerbtn) {
  top: 20px;
  right: 20px;
  z-index: 100;
}
</style>
