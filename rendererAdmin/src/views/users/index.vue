<template>
  <div class="users-page">
    <el-card shadow="never" class="page-card">
      <template #header>
        <div class="page-header">
          <div class="header-left">
            <span class="header-title">用户管理</span>
            <span class="header-count">共 {{ total }} 位用户</span>
          </div>
          <div class="header-right">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索用户名或邮箱"
              style="width: 280px"
              clearable
              :prefix-icon="Search"
              @clear="handleSearch"
              @keyup.enter="handleSearch"
            />
          </div>
        </div>
      </template>

      <el-table :data="userList" v-loading="loading" stripe class="data-table" @sort-change="handleSortChange">
        <el-table-column prop="id" label="ID" width="60" align="center" sortable="custom" />
        <el-table-column label="头像" width="60" align="center">
          <template #default="{ row }">
            <el-avatar :size="32" :src="row.avatar" class="user-avatar">
              {{ row.name?.charAt(0) || '?' }}
            </el-avatar>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="用户" min-width="140" sortable="custom" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" min-width="220" sortable="custom" show-overflow-tooltip />
        <el-table-column prop="taskCount" label="任务数" width="90" align="center" sortable="custom">
          <template #default="{ row }">
            <span class="task-count">{{ row.taskCount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="注册时间" width="160" align="center" sortable="custom">
          <template #default="{ row }">
            {{ formatDate(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" :icon="View" @click="viewUserTasks(row)">
              查看任务
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Search, View } from '@element-plus/icons-vue'
import { getUserList } from '@/api/service'
import type { AdminUserInfo } from '@/api/model/adminModel'

const router = useRouter()
const loading = ref(false)
const userList = ref<AdminUserInfo[]>([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
let rawUsers: any[] = []
let userSortProp = ''
let userSortOrder: 'ascending' | 'descending' | '' = ''

function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

async function fetchUsers() {
  loading.value = true
  try {
    const res = await getUserList({
      page: page.value, pageSize: pageSize.value,
      keyword: searchKeyword.value || undefined,
    })
    rawUsers = res.list
    total.value = res.pagination.total
    applyUserSort()
  } catch { /* */ } finally { loading.value = false }
}

function handleSearch() { page.value = 1; fetchUsers() }
function handleSizeChange(val: number) { pageSize.value = val; fetchUsers() }
function handlePageChange(val: number) { page.value = val; fetchUsers() }

function handleSortChange({ prop, order }: { prop: string; order: 'ascending' | 'descending' | null }) {
  userSortProp = prop || ''
  userSortOrder = order || ''
  applyUserSort()
}

function applyUserSort() {
  if (!userSortOrder) { userList.value = [...rawUsers]; return }
  const sorted = [...rawUsers]
  sorted.sort((a, b) => {
    let va = a[userSortProp], vb = b[userSortProp]
    if (userSortProp === 'createdAt') { va = new Date(va).getTime(); vb = new Date(vb).getTime() }
    if (va == null) return 1; if (vb == null) return -1
    const cmp = typeof va === 'number' ? va - vb : String(va).localeCompare(String(vb))
    return userSortOrder === 'ascending' ? cmp : -cmp
  })
  userList.value = sorted
}
function viewUserTasks(user: AdminUserInfo) {
  router.push({ path: '/tasks', query: { userId: user.id } })
}

onMounted(fetchUsers)
</script>

<style scoped>
.users-page {
  max-width: 1400px;
  margin: 0 auto;
}

.page-card {
  border-radius: 12px;
  border: 1px solid #f0f0f0;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.header-left {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
  color: #262626;
}

.header-count {
  font-size: 13px;
  color: #8c8c8c;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.data-table {
  margin-top: 8px;
}
.data-table ::v-deep(.el-table__body-wrapper)::-webkit-scrollbar {
  display: none;
}
.data-table ::v-deep(.el-table__body-wrapper) {
  scrollbar-width: none;
}

.user-avatar {
  background: #1890ff;
  color: #fff;
  font-weight: 600;
}

.task-count {
  font-weight: 500;
  color: #595959;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}
</style>
