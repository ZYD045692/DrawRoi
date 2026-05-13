<template>
  <div class="task-detail-page">
    <div class="detail-header">
      <el-button @click="$router.back()" :icon="ArrowLeft">返回</el-button>
      <div class="header-title">
        <span>任务详情</span>
        <el-tag :type="getStatusType(taskInfo?.status)" size="small" effect="light" v-if="taskInfo">
          {{ getStatusText(taskInfo.status) }}
        </el-tag>
      </div>
    </div>

    <el-row :gutter="20">
      <el-col :span="7">
        <el-card shadow="never" class="info-card" v-loading="loading">
          <template #header>
            <div class="card-header-title">
              <el-icon><Document /></el-icon>
              <span>基本信息</span>
            </div>
          </template>
          <div class="info-list" v-if="taskInfo">
            <div class="info-item">
              <span class="info-label">任务ID</span>
              <span class="info-value">#{{ taskInfo.id }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">任务名称</span>
              <span class="info-value">{{ taskInfo.name }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">任务类型</span>
              <el-tag :type="taskInfo.taskType === 'single' ? 'primary' : 'success'" size="small">
                {{ taskInfo.taskType === 'single' ? '单图检测' : '批量检测' }}
              </el-tag>
            </div>
            <div class="info-item">
              <span class="info-label">所属用户</span>
              <div class="info-value-stack">
                <span>{{ taskInfo.userName }}</span>
                <span class="sub-text">{{ taskInfo.userEmail }}</span>
              </div>
            </div>
            <div class="info-item">
              <span class="info-label">处理进度</span>
              <span class="info-value">{{ Math.round((taskInfo.processedCount / taskInfo.totalCount) * 100) || 0 }}%</span>
            </div>
            <div class="info-item">
              <span class="info-label">创建时间</span>
              <span class="info-value">{{ formatDate(taskInfo.createdAt) }}</span>
            </div>
            <div class="info-item" v-if="taskInfo.completedAt">
              <span class="info-label">完成时间</span>
              <span class="info-value">{{ formatDate(taskInfo.completedAt) }}</span>
            </div>
            <div class="info-actions">
              <el-button type="primary" :icon="Download" :disabled="taskInfo.status !== 2" @click="downloadResult" style="width: 100%">
                下载全部结果
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="17">
        <el-card shadow="never" class="detail-card" v-loading="detailLoading">
          <template #header>
            <div class="card-header-title">
              <div class="header-left">
                <el-icon><Picture /></el-icon>
                <span>检测记录</span>
                <el-tag size="small" effect="plain">{{ details.length }} 条</el-tag>
                <el-tag v-if="markedCount > 0" type="danger" size="small" effect="light">{{ markedCount }} 已标记</el-tag>
              </div>
              <div class="header-right" v-if="markedCount > 0">
                <el-button type="danger" size="small" :icon="Download" @click="downloadMarked">
                  下载标记项
                </el-button>
              </div>
            </div>
          </template>

          <el-table :data="details" stripe class="detail-table">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="name" label="名称" min-width="100" show-overflow-tooltip />
            <el-table-column label="OPT影像" width="90">
              <template #default="{ row }">
                <el-image v-if="row.optImageUrl" :src="toImageUrl(row.optImageUrl)" style="width: 64px; height: 48px; border-radius: 4px" fit="cover" :preview-src-list="[toImageUrl(row.optImageUrl)!]" />
                <span v-else class="text-muted">-</span>
              </template>
            </el-table-column>
            <el-table-column label="SAR影像" width="90">
              <template #default="{ row }">
                <el-image v-if="row.sarImageUrl" :src="toImageUrl(row.sarImageUrl)" style="width: 64px; height: 48px; border-radius: 4px" fit="cover" :preview-src-list="[toImageUrl(row.sarImageUrl)!]" />
                <span v-else class="text-muted">-</span>
              </template>
            </el-table-column>
            <el-table-column label="检测结果" width="90">
              <template #default="{ row }">
                <el-image v-if="row.resultUrl" :src="toImageUrl(row.resultUrl)" style="width: 64px; height: 48px; border-radius: 4px" fit="cover" :preview-src-list="[toImageUrl(row.resultUrl)!]" />
                <span v-else class="text-muted">-</span>
              </template>
            </el-table-column>
            <el-table-column label="热力图" width="90">
              <template #default="{ row }">
                <el-image v-if="row.resultHeatmapUrl" :src="toImageUrl(row.resultHeatmapUrl)" style="width: 64px; height: 48px; border-radius: 4px" fit="cover" :preview-src-list="[toImageUrl(row.resultHeatmapUrl)!]" />
                <span v-else class="text-muted">-</span>
              </template>
            </el-table-column>
            <el-table-column label="标记" width="90" align="center">
              <template #default="{ row }">
                <el-switch
                  v-model="row.isMarked"
                  :active-icon="CircleClose"
                  :inactive-icon="Check"
                  inline-prompt
                  active-color="#ff4d4f"
                  inactive-color="#52c41a"
                  style="--el-switch-on-color: #ff4d4f; --el-switch-off-color: #52c41a"
                  @change="(val: any) => toggleMark(row, val as boolean)"
                />
              </template>
            </el-table-column>
            <el-table-column label="状态" width="90">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" size="small" effect="light">{{ getStatusText(row.status) }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onActivated, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Document, Picture, Download, CircleClose, Check } from '@element-plus/icons-vue'
import { getAdminTaskDetail, getAdminTaskDetails, downloadAdminTaskResult, downloadAdminBatchResult, markDetail, unmarkDetail, downloadMarkedResults } from '@/api/service'
import { toImageUrl } from '@/utils/image'
import type { AdminTaskInfo, AdminTaskDetail } from '@/api/model/adminModel'

const props = defineProps<{ id: string }>()
const taskId = computed(() => Number(props.id))
const loading = ref(false)
const detailLoading = ref(false)
const taskInfo = ref<AdminTaskInfo | null>(null)
const details = ref<(AdminTaskDetail & { isMarked?: boolean })[]>([])
const markedCount = computed(() => details.value.filter(d => d.isMarked).length)

function getStatusType(s?: number) {
  switch (s) { case 0: return 'info'; case 1: return 'warning'; case 2: return 'success'; case 3: return 'danger'; default: return 'info' }
}
function getStatusText(s?: number) {
  switch (s) { case 0: return '待处理'; case 1: return '处理中'; case 2: return '已完成'; case 3: return '失败'; default: return '未知' }
}
function formatDate(dateStr?: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

async function fetchTaskInfo() {
  loading.value = true
  try { taskInfo.value = await getAdminTaskDetail(taskId.value) } catch { /* */ } finally { loading.value = false }
}
async function fetchDetails() {
  detailLoading.value = true
  try {
    const data = await getAdminTaskDetails(taskId.value)
    details.value = data.map(d => ({ ...d, isMarked: d.isMarked ?? false }))
  } catch { /* */ } finally { detailLoading.value = false }
}

async function toggleMark(row: AdminTaskDetail & { isMarked?: boolean }, val: boolean) {
  try {
    if (val) {
      await markDetail(taskId.value, row.id)
      ElMessage.success('已标记为错误结果')
    } else {
      await unmarkDetail(taskId.value, row.id)
      ElMessage.success('已取消标记')
    }
    row.isMarked = val
  } catch {
    row.isMarked = !val
  }
}

async function downloadResult() {
  if (!taskInfo.value) return
  try {
    const blob = taskInfo.value.taskType === 'single' ? await downloadAdminTaskResult(taskId.value, 'all') : await downloadAdminBatchResult(taskId.value)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `${taskInfo.value.name}_result.zip`; document.body.appendChild(a); a.click(); document.body.removeChild(a)
    URL.revokeObjectURL(url); ElMessage.success('下载成功')
  } catch { ElMessage.error('下载失败') }
}

async function downloadMarked() {
  const markedIds = details.value.filter(d => d.isMarked).map(d => d.id)
  if (markedIds.length === 0) {
    ElMessage.warning('没有标记的记录')
    return
  }
  try {
    ElMessage.info('正在打包...')
    const blob = await downloadMarkedResults(markedIds)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `marked_errors_task_${taskId.value}.zip`; document.body.appendChild(a); a.click(); document.body.removeChild(a)
    URL.revokeObjectURL(url); ElMessage.success('下载成功')
  } catch { ElMessage.error('下载失败') }
}

onActivated(() => { fetchTaskInfo(); fetchDetails() })
watch(() => props.id, () => { fetchTaskInfo(); fetchDetails() })
</script>

<style scoped>
.task-detail-page { max-width: 1400px; margin: 0 auto; }
.detail-header { display: flex; align-items: center; gap: 16px; margin-bottom: 24px; }
.header-title { display: flex; align-items: center; gap: 10px; font-size: 18px; font-weight: 600; color: #262626; }
.info-card, .detail-card { border-radius: 12px; border: 1px solid #f0f0f0; }
.card-header-title { display: flex; align-items: center; justify-content: space-between; font-size: 15px; font-weight: 600; color: #262626; }
.header-left { display: flex; align-items: center; gap: 8px; }
.header-right { display: flex; align-items: center; gap: 10px; }
.info-list { display: flex; flex-direction: column; gap: 4px; }
.info-item { display: flex; align-items: flex-start; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #f5f5f5; }
.info-item:last-child { border-bottom: none; }
.info-label { color: #8c8c8c; font-size: 13px; flex-shrink: 0; }
.info-value { color: #262626; font-size: 13px; font-weight: 500; text-align: right; max-width: 60%; word-break: break-all; }
.info-value-stack { display: flex; flex-direction: column; align-items: flex-end; gap: 2px; }
.sub-text { font-size: 12px; color: #8c8c8c; }
.info-actions { margin-top: 16px; padding-top: 16px; border-top: 1px solid #f5f5f5; }
.text-muted { color: #bfbfbf; font-size: 13px; }
.detail-table { margin-top: 4px; }
.detail-table ::v-deep(.el-table__body-wrapper)::-webkit-scrollbar {
  display: none;
}
.detail-table ::v-deep(.el-table__body-wrapper) {
  scrollbar-width: none;
}
</style>
