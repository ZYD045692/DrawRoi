<template>
  <div class="admins-page">
    <el-card shadow="never" class="page-card">
      <template #header>
        <div class="page-header">
          <div class="header-left">
            <span class="header-title">管理员管理</span>
            <span class="header-count">共 {{ total }} 位管理员</span>
          </div>
          <div class="header-right">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索姓名或邮箱"
              style="width: 280px"
              clearable
              :prefix-icon="Search"
              @clear="handleSearch"
              @keyup.enter="handleSearch"
            />
            <el-button v-if="isSuper" type="primary" @click="showCreate = true">
              新建管理员
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="adminList" v-loading="loading" stripe class="data-table" @sort-change="handleSortChange">
        <el-table-column prop="id" label="ID" width="80" align="center" sortable="custom" />
        <el-table-column label="头像" width="60" align="center">
          <template #default="{ row }">
            <el-avatar :size="32" :src="row.avatar" class="admin-avatar">
              {{ row.name?.charAt(0) || '?' }}
            </el-avatar>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="用户" min-width="140" sortable="custom" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" min-width="220" sortable="custom" show-overflow-tooltip />
        <el-table-column prop="role" label="角色" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.role === 1 ? 'danger' : 'primary'" size="small">
              {{ row.role === 1 ? 'super' : 'common' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="160" align="center" sortable="custom">
          <template #default="{ row }">
            {{ formatDate(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column v-if="isSuper" label="操作" width="100" align="center" fixed="right">
          <template #default="{ row }">
            <el-popconfirm
              title="确定删除该管理员？"
              confirm-button-text="确定"
              cancel-button-text="取消"
              @confirm="handleDelete(row)"
            >
              <template #reference>
                <el-button link type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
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

    <!-- 新建管理员对话框 -->
    <div v-if="showCreate" class="create-overlay" @click="showCreate = false">
      <div class="create-container" @click.stop>
        <div class="create-card">
          <div class="create-top">
            <h2 class="create-title">新建管理员</h2>
          </div>

          <div class="create-middle">
            <el-form ref="formRef" :model="createForm" :rules="formRules" label-position="top">
              <el-form-item label="姓名" prop="name">
                <el-input v-model="createForm.name" placeholder="请输入姓名" />
              </el-form-item>
              <el-form-item label="邮箱" prop="email">
                <el-input v-model="createForm.email" placeholder="请输入邮箱" />
              </el-form-item>
              <el-form-item label="密码" prop="password">
                <el-input v-model="createForm.password" type="password" show-password placeholder="请输入密码" />
              </el-form-item>
              <el-form-item label="确认密码" prop="confirmPassword">
                <el-input v-model="createForm.confirmPassword" type="password" show-password placeholder="请再次输入密码" />
              </el-form-item>
            </el-form>
          </div>

          <div class="create-bottom">
            <el-button class="custom-button confirm-button" :loading="submitLoading" @click="handleCreate">
              确定
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onActivated } from 'vue'
import { Search } from '@element-plus/icons-vue'
// ElMessage 由 unplugin-auto-import 自动注入
import type { FormInstance, FormRules } from 'element-plus'
import { getAdminList, createAdmin, deleteAdmin } from '@/api/service'
import { useAdminAuthStore } from '@/stores/adminAuth'
import type { AdminManagerInfo } from '@/api/model/adminModel'

async function sha256(plain: string): Promise<string> {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(plain))
  return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, '0')).join('')
}

const adminAuth = useAdminAuthStore()
const isSuper = computed(() => adminAuth.adminInfo?.role === 1)

const loading = ref(false)
const adminList = ref<AdminManagerInfo[]>([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
let rawAdmins: AdminManagerInfo[] = []
let sortProp = ''
let sortOrder: 'ascending' | 'descending' | '' = ''

const showCreate = ref(false)
const formRef = ref<FormInstance>()
const createForm = ref({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
})

const validateConfirmPassword = (_rule: unknown, value: string, callback: (error?: Error) => void) => {
  if (value !== createForm.value.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const formRules: FormRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' },
  ],
}

function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

async function fetchAdmins() {
  loading.value = true
  try {
    const res = await getAdminList({
      page: page.value, pageSize: pageSize.value,
      keyword: searchKeyword.value || undefined,
    })
    rawAdmins = res.list
    total.value = res.pagination.total
    applySort()
  } catch { /* */ } finally { loading.value = false }
}

function handleSearch() { page.value = 1; fetchAdmins() }
function handleSizeChange(val: number) { pageSize.value = val; fetchAdmins() }
function handlePageChange(val: number) { page.value = val; fetchAdmins() }

function handleSortChange({ prop, order }: { prop: string; order: 'ascending' | 'descending' | null }) {
  sortProp = prop || ''
  sortOrder = order || ''
  applySort()
}

function applySort() {
  if (!sortOrder) { adminList.value = [...rawAdmins]; return }
  const sorted = [...rawAdmins]
  sorted.sort((a, b) => {
    let va = a[sortProp as keyof AdminManagerInfo], vb = b[sortProp as keyof AdminManagerInfo]
    if (sortProp === 'createdAt') { va = new Date(va as string).getTime(); vb = new Date(vb as string).getTime() }
    if (va == null) return 1; if (vb == null) return -1
    const cmp = typeof va === 'number' ? va - (vb as number) : String(va).localeCompare(String(vb))
    return sortOrder === 'ascending' ? cmp : -cmp
  })
  adminList.value = sorted
}

const submitLoading = ref(false)

async function handleCreate() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      const hashedPassword = await sha256(createForm.value.password)
      await createAdmin({
        name: createForm.value.name,
        email: createForm.value.email,
        password: hashedPassword,
      })
      ElMessage.success('创建成功')
      showCreate.value = false
      createForm.value = { name: '', email: '', password: '', confirmPassword: '' }
      fetchAdmins()
    } catch (err: unknown) {
      ElMessage.error(err instanceof Error ? err.message : '创建失败')
    } finally {
      submitLoading.value = false
    }
  })
}

async function handleDelete(row: AdminManagerInfo) {
  try {
    await deleteAdmin(row.id)
    ElMessage.success('删除成功')
    fetchAdmins()
  } catch (err: unknown) {
    ElMessage.error(err instanceof Error ? err.message : '删除失败')
  }
}

onMounted(fetchAdmins)
onActivated(fetchAdmins)
</script>

<style scoped>
.admins-page {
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

.admin-avatar {
  background: #1890ff;
  color: #fff;
  font-weight: 600;
}
.data-table :deep(.el-table__body-wrapper)::-webkit-scrollbar {
  display: none;
}
.data-table :deep(.el-table__body-wrapper) {
  scrollbar-width: none;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

/* 新建管理员对话框样式 */
.create-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.create-container {
  width: 600px;
  background-color: white;
  border-radius: 8px;
  box-shadow: 2px 6px rgba(0, 0, 0, 0.1);
  padding: 30px 50px;
  z-index: 1000;
}

.create-top {
  text-align: left;
  margin-bottom: 30px;
}

.create-title {
  font-size: 24px;
  font-weight: bold;
  margin: 0;
}

.create-middle {
  margin-bottom: 30px;
}

.create-bottom {
  display: flex;
  justify-content: flex-end;
}

:deep(.el-input__wrapper) {
  border-radius: 12px !important;
  box-shadow: 0 0 0 1px #dcdfe6 inset !important;
  transition: all 0.3s ease;
  background-color: #ffffff !important;
  padding: 3px 15px !important;
  height: 36px !important;
}

:deep(.el-input__inner) {
  border-radius: 12px !important;
  color: #333333 !important;
  height: 100% !important;
  line-height: 36px !important;
  padding: 0 !important;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 2px #b3d8ff inset !important;
}

:deep(.el-input__wrapper.is-focus),
:deep(.el-input__wrapper:focus-within) {
  box-shadow: 0 0 0 1.5px #4a9eff inset !important;
}

:deep(.el-form-item) {
  margin-bottom: 20px !important;
}

.custom-button {
  height: 40px;
  padding: 16px 16px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.confirm-button {
  background-color: #626aef !important;
  border-color: #626aef !important;
  color: white !important;
}

.custom-button:hover {
  opacity: 0.9;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}
</style>
