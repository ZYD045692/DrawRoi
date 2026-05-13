<template>
  <div class="models-page">
    <el-card shadow="never" class="page-card">
      <template #header>
        <div class="page-header">
          <div class="header-left">
            <span class="header-title">模型管理</span>
            <span class="header-count">共 {{ total }} 个模型</span>
          </div>
          <div class="header-right">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索模型名称"
              style="width: 240px"
              clearable
              :prefix-icon="Search"
              @clear="handleSearch"
              @keyup.enter="handleSearch"
            />
            <el-button type="primary" :icon="Plus" @click="handleCreate">
              新增模型
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="modelList" v-loading="loading" stripe class="data-table" @sort-change="handleSortChange">
        <el-table-column prop="id" label="ID" width="70" sortable="custom" />
        <el-table-column prop="name" label="模型名称" min-width="160" show-overflow-tooltip sortable="custom" />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.description" class="text-secondary">{{ row.description }}</span>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="batchSize" label="批量大小" width="100" sortable="custom" />
        <el-table-column prop="status" label="状态" width="100" sortable="custom">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="endpointUrl" label="服务地址" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.endpointUrl" class="text-secondary">{{ row.endpointUrl }}</span>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="170" sortable="custom">
          <template #default="{ row }">
            {{ formatDate(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column prop="updatedAt" label="更新时间" width="170" sortable="custom">
          <template #default="{ row }">
            {{ formatDate(row.updatedAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" :icon="Edit" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-popconfirm title="确定删除此模型？" confirm-button-type="danger" @confirm="handleDelete(row)">
              <template #reference>
                <el-button link type="danger" size="small" :icon="Delete">删除</el-button>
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

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑模型' : '新增模型'"
      width="520px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="formRules"
        label-width="100px"
        class="model-form"
      >
        <el-form-item label="模型名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入模型名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="服务地址" prop="endpointUrl">
          <el-input v-model="form.endpointUrl" placeholder="请输入推理服务地址，如 http://localhost:5000" />
        </el-form-item>
        <el-form-item label="批量大小" prop="batchSize">
          <el-input-number v-model="form.batchSize" :min="1" :max="100" placeholder="每批推理数量" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="form.status">
            <el-radio :label="1">启用</el-radio>
            <el-radio :label="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入模型描述"
            maxlength="255"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确认
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onActivated, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Plus, Edit, Delete } from '@element-plus/icons-vue'
import { getModelList, createModel, updateModel, deleteModel } from '@/api/service'
import type { AdminModelInfo } from '@/api/model/adminModel'
import type { FormInstance, FormRules } from 'element-plus'

const loading = ref(false)
const submitLoading = ref(false)
const modelList = ref<AdminModelInfo[]>([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
let rawModels: any[] = []
let modelSortProp = ''
let modelSortOrder: 'ascending' | 'descending' | '' = ''

const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref<number | null>(null)
const formRef = ref<FormInstance>()

const form = reactive({
  name: '',
  endpointUrl: '',
  status: 1 as number,
  batchSize: 2 as number,
  description: '',
})

const formRules: FormRules = {
  name: [
    { required: true, message: '请输入模型名称', trigger: 'blur' },
    { min: 1, max: 50, message: '长度在 1 到 50 个字符', trigger: 'blur' },
  ],
  endpointUrl: [
    { required: true, message: '请输入服务地址', trigger: 'blur' },
  ],
  status: [
    { required: true, message: '请选择状态', trigger: 'change' },
  ],
}

function formatDate(dateStr?: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function fetchModels() {
  loading.value = true
  try {
    const res = await getModelList({
      page: page.value,
      pageSize: pageSize.value,
      keyword: searchKeyword.value || undefined,
    })
    rawModels = res.list
    total.value = res.pagination.total
    applyModelSort()
  } catch {
    ElMessage.error('加载模型列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  fetchModels()
}

function handleSizeChange(val: number) {
  pageSize.value = val
  fetchModels()
}

function handlePageChange(val: number) {
  page.value = val
  fetchModels()
}

function handleSortChange({ prop, order }: { prop: string; order: 'ascending' | 'descending' | null }) {
  modelSortProp = prop || ''
  modelSortOrder = order || ''
  applyModelSort()
}

function applyModelSort() {
  if (!modelSortOrder) { modelList.value = [...rawModels]; return }
  const sorted = [...rawModels]
  sorted.sort((a, b) => {
    let va = a[modelSortProp], vb = b[modelSortProp]
    if (modelSortProp === 'createdAt' || modelSortProp === 'updatedAt') {
      va = new Date(va).getTime(); vb = new Date(vb).getTime()
    }
    if (va == null) return 1; if (vb == null) return -1
    const cmp = typeof va === 'number' ? va - vb : String(va).localeCompare(String(vb))
    return modelSortOrder === 'ascending' ? cmp : -cmp
  })
  modelList.value = sorted
}

function resetForm() {
  form.name = ''
  form.endpointUrl = ''
  form.status = 1
  form.batchSize = 2
  form.description = ''
  editingId.value = null
}

function handleCreate() {
  resetForm()
  isEdit.value = false
  dialogVisible.value = true
}

function handleEdit(row: AdminModelInfo) {
  resetForm()
  isEdit.value = true
  editingId.value = row.id
  form.name = row.name
  form.endpointUrl = row.endpointUrl || ''
  form.status = row.status
  form.batchSize = row.batchSize ?? 2
  form.description = row.description || ''
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      const payload = {
        name: form.name,
        endpointUrl: form.endpointUrl,
        status: form.status,
        batchSize: form.batchSize,
        description: form.description,
      }
      if (isEdit.value && editingId.value !== null) {
        await updateModel(editingId.value, payload)
        ElMessage.success('更新成功')
      } else {
        await createModel(payload)
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      fetchModels()
    } catch {
      ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
    } finally {
      submitLoading.value = false
    }
  })
}

async function handleDelete(row: AdminModelInfo) {
  try { await deleteModel(row.id); ElMessage.success('删除成功'); fetchModels() } catch { ElMessage.error('删除失败') }
}

onMounted(fetchModels)
onActivated(fetchModels)
</script>

<style scoped>
.models-page {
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

.text-secondary {
  color: #595959;
}

.text-muted {
  color: #bfbfbf;
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.model-form :deep(.el-form-item) {
  margin-bottom: 20px;
}
</style>
