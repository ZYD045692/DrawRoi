<template>
  <div class="tasks-page">
    <el-card shadow="never" class="page-card">
      <template #header>
        <div class="page-header">
          <div class="header-left">
            <span class="header-title">任务管理</span>
            <span class="header-count">共 {{ total }} 个任务</span>
            <el-button link type="primary" size="small" :icon="Refresh" @click="fetchTasks" :loading="loading">刷新</el-button>
          </div>
          <div class="header-filters">
            <el-select v-model="filterStatus" placeholder="任务状态" clearable style="width: 130px" @change="handleSearch">
              <el-option label="待处理" :value="0" />
              <el-option label="处理中" :value="1" />
              <el-option label="已完成" :value="2" />
              <el-option label="失败" :value="3" />
            </el-select>
            <el-input v-model="searchId" placeholder="任务ID" style="width: 120px" clearable :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
            <el-input v-model="searchUserId" placeholder="用户ID" style="width: 120px" clearable :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
            <el-input v-model="searchKeyword" placeholder="搜索任务名" style="width: 180px" clearable :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
            <el-input v-model="searchModelName" placeholder="搜索模型名" style="width: 160px" clearable :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
          </div>
          <el-button v-if="selectedTasks.length > 0" type="primary" size="small" @click="batchMarkSelected">
            标记选中 ({{ selectedTasks.length }})
          </el-button>
        </div>
      </template>

      <el-table :data="taskList" v-loading="loading" stripe class="data-table" @selection-change="handleSelectionChange" @sort-change="handleSortChange">
        <el-table-column type="selection" width="48" />
        <el-table-column prop="id" label="ID" width="70" sortable="custom" />
        <el-table-column prop="name" label="任务名称" min-width="160" show-overflow-tooltip sortable="custom" />
        <el-table-column label="用户" min-width="160" sortable="custom" sort-by="userName">
          <template #default="{ row }">
            <div class="user-cell">
              <span class="user-name">{{ row.userName }}</span>
              <span class="user-email">{{ row.userEmail }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="model" label="模型" width="120" show-overflow-tooltip sortable="custom" />
        <el-table-column prop="taskType" label="类型" width="90" sortable="custom">
          <template #default="{ row }">
            <el-tag :type="row.taskType === 'single' ? 'primary' : 'success'" size="small" effect="light">
              {{ row.taskType === 'single' ? '单图' : '批量' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" sortable="custom">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small" effect="light">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="progress" label="进度" width="80" sortable="custom">
          <template #default="{ row }">
            <span>{{ Math.round((row.processedCount / row.totalCount) * 100) || 0 }}%</span>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="150" sortable="custom">
          <template #default="{ row }">
            {{ formatDate(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <div class="action-row">
              <el-button link type="primary" size="small" :icon="View" @click="viewDetail(row)">详情</el-button>
              <el-button link type="warning" size="small" :icon="View" @click="goReview(row)">审查</el-button>
              <el-button link type="success" size="small" :icon="Download" :disabled="row.status !== 2" @click="downloadResult(row)">下载</el-button>
              <el-popconfirm title="确定删除此任务？" confirm-button-type="danger" @confirm="deleteTask(row)">
                <template #reference>
                  <el-button link type="danger" size="small" :icon="Delete">删除</el-button>
                </template>
              </el-popconfirm>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :page-sizes="[10, 20, 50]" :total="total"
          layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handlePageChange" />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Download, View, Delete, Refresh } from '@element-plus/icons-vue'
import { getAllTaskList, deleteAdminTask, downloadAdminTaskResult, downloadAdminBatchResult, batchMarkTasks } from '@/api/service'
import type { AdminTaskInfo } from '@/api/model/adminModel'
import { TaskStatus } from '@/api/model/commonModel'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const taskList = ref<AdminTaskInfo[]>([])

const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
const searchId = ref<number | undefined>(undefined)
const searchUserId = ref<string>(route.query.userId as string || '')
const searchModelName = ref('')
const filterStatus = ref<number | undefined>(undefined)
const selectedTasks = ref<AdminTaskInfo[]>([])
let rawTasks: any[] = []
let taskSortProp = ''
let taskSortOrder: 'ascending' | 'descending' | '' = ''

function getStatusType(s: number) {
  switch (s) { case 0: return 'info'; case 1: return 'warning'; case 2: return 'success'; case 3: return 'danger'; default: return 'info' }
}
function getStatusText(s: number) {
  switch (s) { case 0: return '待处理'; case 1: return '处理中'; case 2: return '已完成'; case 3: return '失败'; default: return '未知' }
}
function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

async function fetchTasks() {
  loading.value = true
  try {
    const res = await getAllTaskList({
      page: page.value, pageSize: pageSize.value,
      status: filterStatus.value,
      keyword: searchKeyword.value || undefined,
      id: searchId.value || undefined,
      userId: searchUserId.value || undefined,
      modelName: searchModelName.value || undefined,
    })
    rawTasks = res.list
    total.value = res.pagination.total
    applyTaskSort()
  } catch { /* */ } finally { loading.value = false }
}
function handleSearch() { page.value = 1; fetchTasks() }
function handleSizeChange(val: number) { pageSize.value = val; fetchTasks() }
function handlePageChange(val: number) { page.value = val; fetchTasks() }
function handleSelectionChange(sel: AdminTaskInfo[]) { selectedTasks.value = sel }

async function batchMarkSelected() {
  const ids = selectedTasks.value.map(t => t.id)
  if (ids.length === 0) return
  try {
    await ElMessageBox.confirm(`确定标记选中的 ${ids.length} 个任务？`, '批量标记', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
  } catch { return }
  try {
    const count = await batchMarkTasks(ids)
    ElMessage.success(`成功标记 ${count} 条记录`)
    fetchTasks()
  } catch {
    ElMessage.error('批量标记失败')
  }
}

function handleSortChange({ prop, order }: { prop: string; order: 'ascending' | 'descending' | null }) {
  taskSortProp = prop || ''
  taskSortOrder = order || ''
  applyTaskSort()
}

function applyTaskSort() {
  if (!taskSortOrder) { taskList.value = [...rawTasks]; return }
  const sorted = [...rawTasks]
  sorted.sort((a, b) => {
    let va: any, vb: any
    if (taskSortProp === 'progress') {
      va = a.totalCount ? a.processedCount / a.totalCount : 0
      vb = b.totalCount ? b.processedCount / b.totalCount : 0
    } else {
      va = a[taskSortProp]; vb = b[taskSortProp]
    }
    if (taskSortProp === 'createdAt') { va = new Date(va).getTime(); vb = new Date(vb).getTime() }
    if (va == null) return 1; if (vb == null) return -1
    const cmp = typeof va === 'number' ? va - vb : String(va).localeCompare(String(vb))
    return taskSortOrder === 'ascending' ? cmp : -cmp
  })
  taskList.value = sorted
}
function viewDetail(t: AdminTaskInfo) { router.push(`/task/${t.id}`) }
function goReview(t: AdminTaskInfo) { router.push({ path: '/review', query: { taskId: t.id } }) }

async function downloadResult(t: AdminTaskInfo) {
  try {
    const blob = t.taskType === 'single' ? await downloadAdminTaskResult(t.id, 'all') : await downloadAdminBatchResult(t.id)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `${t.name}_result.zip`; document.body.appendChild(a); a.click(); document.body.removeChild(a)
    URL.revokeObjectURL(url); ElMessage.success('下载成功')
  } catch { ElMessage.error('下载失败') }
}
async function deleteTask(t: AdminTaskInfo) {
  try { await deleteAdminTask(t.id); ElMessage.success('删除成功'); fetchTasks() } catch { ElMessage.error('删除失败') }
}

onMounted(() => { fetchTasks() })
watch(() => route.query.userId, (val) => {
  searchUserId.value = (val as string) || ''
  page.value = 1
  fetchTasks()
})
</script>

<style scoped>
.tasks-page { max-width: 1400px; margin: 0 auto; }
.page-card { border-radius: 12px; border: 1px solid #f0f0f0; }
.page-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
.header-left { display: flex; align-items: center; gap: 12px; height: 32px; }
.header-title { font-size: 16px; font-weight: 600; color: #262626; }
.header-count { font-size: 13px; color: #8c8c8c; }
.header-filters { display: flex; gap: 10px; }
.table-toolbar { margin-bottom: 16px; }
.data-table { margin-top: 8px; }
.data-table ::v-deep(.el-table__body-wrapper)::-webkit-scrollbar {
  display: none;
}
.data-table ::v-deep(.el-table__body-wrapper) {
  scrollbar-width: none;
}
.user-cell { display: flex; flex-direction: column; }
.user-name { font-weight: 500; color: #262626; font-size: 13px; }
.user-email { font-size: 12px; color: #8c8c8c; }
.pagination-wrapper { display: flex; justify-content: flex-end; margin-top: 20px; padding-top: 16px; border-top: 1px solid #f0f0f0; }
.action-row { display: flex; gap: 8px; }
</style>
