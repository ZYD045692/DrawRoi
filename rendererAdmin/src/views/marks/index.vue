<template>
  <div class="marks-page">
    <el-card shadow="never" class="page-card">
      <template #header>
        <div class="page-header">
          <div class="header-left">
            <span class="header-title">标记管理</span>
            <span class="header-count">共 {{ total }} 条标记</span>
          </div>
          <div class="header-right">
            <div class="header-filters">
              <el-input v-model="searchTaskName" placeholder="搜索任务名" style="width: 180px" clearable :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
              <el-input v-model="searchModelName" placeholder="搜索模型名" style="width: 160px" clearable :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
            </div>
            <el-button v-if="selectedMarks.length > 0" type="danger" :icon="Delete" @click="batchUnmarkSelected">
              取消标记 ({{ selectedMarks.length }})
            </el-button>
            <el-button v-if="selectedMarks.length > 0" type="primary" :icon="Download" @click="downloadSelected">
              下载选中 ({{ selectedMarks.length }})
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="marks" v-loading="loading" stripe class="data-table" @selection-change="handleSelectionChange" @sort-change="handleSortChange">
        <el-table-column type="selection" width="48" />
        <el-table-column prop="detailId" label="ID" width="70" sortable="custom" />
        <el-table-column prop="detailName" label="名称" min-width="120" show-overflow-tooltip sortable="custom" />
        <el-table-column prop="taskName" label="所属任务" min-width="140" show-overflow-tooltip sortable="custom" />
        <el-table-column label="预览" min-width="380">
          <template #default="{ row }">
            <div class="image-thumbs">
              <div v-if="row.optImageUrl" class="thumb-wrap" title="OPT" @click="preview(row.optImageUrl)">
                <el-image :src="toImageUrl(row.optImageUrl)" fit="contain" class="thumb" :preview-src-list="[]" />
              </div>
              <div v-if="row.sarImageUrl" class="thumb-wrap" title="SAR" @click="preview(row.sarImageUrl)">
                <el-image :src="toImageUrl(row.sarImageUrl)" fit="contain" class="thumb" :preview-src-list="[]" />
              </div>
              <div v-if="row.resultUrl" class="thumb-wrap" title="结果" @click="preview(row.resultUrl)">
                <el-image :src="toImageUrl(row.resultUrl)" fit="contain" class="thumb" :preview-src-list="[]" />
              </div>
              <div v-if="row.resultHeatmapUrl" class="thumb-wrap" title="热力图" @click="preview(row.resultHeatmapUrl)">
                <el-image :src="toImageUrl(row.resultHeatmapUrl)" fit="contain" class="thumb" :preview-src-list="[]" />
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="modelName" label="模型" width="120" show-overflow-tooltip sortable="custom" />
        <el-table-column prop="createdAt" label="标记时间" width="160" sortable="custom" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="goReview(row.taskId)">审查</el-button>
            <el-popconfirm title="确定取消标记？" @confirm="unmark(row)">
              <template #reference>
                <el-button link type="danger" size="small">取消标记</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :page-sizes="[10, 20, 50]" :total="total"
          layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handlePageChange" />
      </div>
    </el-card>

    <el-image-viewer v-if="previewVisible" :url-list="previewList" @close="previewVisible = false" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search, Download, Delete } from '@element-plus/icons-vue'
import { getAllMarks, unmarkDetail, downloadMarkedResults } from '@/api/service'
import { toImageUrl } from '@/utils/image'

const router = useRouter()
const loading = ref(false)
const marks = ref<any[]>([])
const selectedMarks = ref<any[]>([])
const previewVisible = ref(false)
const previewList = ref<string[]>([])

const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchTaskName = ref('')
const searchModelName = ref('')
let rawMarks: any[] = []

function preview(url: string) {
  previewList.value = [toImageUrl(url)!]
  previewVisible.value = true
}

async function fetchMarks() {
  loading.value = true
  try {
    const res = await getAllMarks({
      page: page.value,
      pageSize: pageSize.value,
      taskName: searchTaskName.value || undefined,
      modelName: searchModelName.value || undefined,
    })
    rawMarks = res.list ?? []
    total.value = res.pagination?.total ?? rawMarks.length
    applySort()
  } catch { /* */ } finally { loading.value = false }
}

function handleSearch() { page.value = 1; fetchMarks() }
function handleSizeChange(val: number) { pageSize.value = val; fetchMarks() }
function handlePageChange(val: number) { page.value = val; fetchMarks() }

let currentSortProp = ''
let currentSortOrder: 'ascending' | 'descending' | '' = ''

function handleSortChange({ prop, order }: { prop: string; order: 'ascending' | 'descending' | null }) {
  currentSortProp = prop || ''
  currentSortOrder = order || ''
  applySort()
}

function applySort() {
  if (!currentSortOrder) {
    marks.value = [...rawMarks]
    return
  }
  const sorted = [...rawMarks]
  sorted.sort((a, b) => {
    let va = a[currentSortProp], vb = b[currentSortProp]
    if (currentSortProp === 'createdAt') {
      va = new Date(va).getTime(); vb = new Date(vb).getTime()
    }
    if (va == null) return 1; if (vb == null) return -1
    const cmp = typeof va === 'number' ? va - vb : String(va).localeCompare(String(vb))
    return currentSortOrder === 'ascending' ? cmp : -cmp
  })
  marks.value = sorted
}

function handleSelectionChange(sel: any[]) {
  selectedMarks.value = sel
}

function goReview(taskId: number) {
  router.push({ path: '/review', query: { taskId } })
}

async function unmark(row: any) {
  try {
    await unmarkDetail(row.taskId, row.detailId)
    ElMessage.success('已取消标记')
    fetchMarks()
  } catch { /* */ }
}

async function batchUnmarkSelected() {
  const items = [...selectedMarks.value]
  if (items.length === 0) return
  try {
    await Promise.all(items.map(m => unmarkDetail(m.taskId, m.detailId)))
    ElMessage.success(`已取消 ${items.length} 条标记`)
    fetchMarks()
  } catch { /* */ }
}

async function downloadSelected() {
  const ids = selectedMarks.value.map(m => m.detailId)
  if (ids.length === 0) {
    ElMessage.warning('请先选择要下载的标记项')
    return
  }
  try {
    const blob = await downloadMarkedResults(ids)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `marked_results_${Date.now()}.zip`; document.body.appendChild(a); a.click(); document.body.removeChild(a)
    URL.revokeObjectURL(url); ElMessage.success('下载成功')
  } catch (e: any) {
    console.error('下载失败:', e)
    ElMessage.error(e?.message || '下载失败')
  }
}

onMounted(fetchMarks)
</script>

<style scoped>
.marks-page { max-width: 1400px; margin: 0 auto; }
.page-card { border-radius: 12px; border: 1px solid #f0f0f0; }
.page-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
.header-left { display: flex; align-items: baseline; gap: 12px; }
.header-right { display: flex; align-items: center; gap: 12px; }
.header-title { font-size: 16px; font-weight: 600; color: #262626; }
.header-count { font-size: 13px; color: #8c8c8c; }
.header-filters { display: flex; gap: 10px; }
.image-thumbs { display: flex; gap: 8px; flex-wrap: wrap; }
.image-thumbs .thumb-wrap { width: 64px; height: 64px; border-radius: 4px; overflow: hidden; background: #f5f5f5; display: flex; align-items: center; justify-content: center; }
.image-thumbs .thumb { width: 100%; height: 100%; cursor: pointer; }
.data-table { margin-top: 8px; }
.data-table ::v-deep(.el-table__body-wrapper)::-webkit-scrollbar { display: none; }
.data-table ::v-deep(.el-table__body-wrapper) { scrollbar-width: none; }
.pagination-wrapper { display: flex; justify-content: flex-end; margin-top: 20px; padding-top: 16px; border-top: 1px solid #f0f0f0; }
</style>
