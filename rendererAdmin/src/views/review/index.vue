<template>
  <div class="review-page" v-loading="loading">
    <div class="review-header">
      <div class="review-title-row">
        <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
        <h2 class="page-title">对比审查</h2>
      </div>
      <div class="review-stats">
        <el-tag type="info">{{ currentIndex + 1 }} / {{ items.length }}</el-tag>
        <el-tag v-if="markedCount > 0" type="danger">已标记 {{ markedCount }} 条</el-tag>
      </div>
    </div>

    <div v-if="items.length > 0" class="review-body">
      <div class="review-images">
        <div class="image-panel">
          <div class="panel-label">OPT 影像</div>
          <el-image :src="toImageUrl(currentItem.optImageUrl)" fit="contain" class="review-image" :preview-src-list="[toImageUrl(currentItem.optImageUrl)!]" />
        </div>
        <div class="image-panel">
          <div class="panel-label">SAR 影像</div>
          <el-image :src="toImageUrl(currentItem.sarImageUrl)" fit="contain" class="review-image" :preview-src-list="[toImageUrl(currentItem.sarImageUrl)!]" />
        </div>
        <div class="image-panel">
          <div class="panel-label">检测结果</div>
          <el-image v-if="currentItem.resultUrl" :src="toImageUrl(currentItem.resultUrl)" fit="contain" class="review-image" :preview-src-list="[toImageUrl(currentItem.resultUrl)!]" />
          <div v-else class="no-result">暂无结果</div>
        </div>
        <div class="image-panel">
          <div class="panel-label">热力图</div>
          <el-image v-if="currentItem.resultHeatmapUrl" :src="toImageUrl(currentItem.resultHeatmapUrl)" fit="contain" class="review-image" :preview-src-list="[toImageUrl(currentItem.resultHeatmapUrl)!]" />
          <div v-else class="no-result">暂无热力图</div>
        </div>
      </div>

      <div class="review-actions">
        <el-button size="large" @click="prev" :disabled="currentIndex === 0">
          <el-icon><ArrowLeft /></el-icon> 上一个
        </el-button>

        <el-button
          size="large"
          :type="currentItem.isMarked ? 'success' : 'danger'"
          @click="toggleMark"
        >
          <el-icon><CircleCheck v-if="currentItem.isMarked" /><CircleClose v-else /></el-icon>
          {{ currentItem.isMarked ? '已标记（点击取消）' : '标记为错误' }}
        </el-button>

        <el-button size="large" @click="next" :disabled="currentIndex === items.length - 1">
          下一个 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>

      <div class="review-info">
        <span>名称: {{ currentItem.name }}</span>
        <span>ID: #{{ currentItem.detailId }}</span>
      </div>
    </div>

    <el-empty v-else description="暂无需要审查的记录" />

    <div class="review-footer" v-if="markedCount > 0">
      <el-button type="primary" size="large" :icon="Download" @click="downloadMarked">
        下载标记项 ({{ markedCount }})
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onActivated, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight, CircleCheck, CircleClose, Download } from '@element-plus/icons-vue'
import { getAdminTaskDetails, markDetail, unmarkDetail, downloadMarkedResults } from '@/api/service'
import { toImageUrl } from '@/utils/image'

interface ReviewItem {
  detailId: number
  taskId: number
  name: string
  optImageUrl: string
  sarImageUrl: string
  resultUrl?: string
  resultHeatmapUrl?: string
  isMarked: boolean
}

const route = useRoute()
const router = useRouter()
const taskId = computed(() => Number(route.query.taskId))

function goBack() {
  router.back()
}

const items = ref<ReviewItem[]>([])
const loading = ref(false)
const currentIndex = ref(0)
const currentItem = computed(() => items.value[currentIndex.value] || {} as ReviewItem)
const markedCount = computed(() => items.value.filter(i => i.isMarked).length)

async function fetchItems() {
  if (!taskId.value || isNaN(taskId.value)) return
  loading.value = true
  try {
    const details = await getAdminTaskDetails(taskId.value)
    items.value = details.map(d => ({
      detailId: d.id,
      taskId: d.taskId,
      name: d.name,
      optImageUrl: d.optImageUrl,
      sarImageUrl: d.sarImageUrl,
      resultUrl: d.resultUrl,
      resultHeatmapUrl: d.resultHeatmapUrl,
      isMarked: d.isMarked ?? false,
    }))
  } catch {
    ElMessage.error('加载审查数据失败')
  } finally {
    loading.value = false
  }
}

function prev() {
  if (currentIndex.value > 0) currentIndex.value--
}

function next() {
  if (currentIndex.value < items.value.length - 1) currentIndex.value++
}

async function toggleMark() {
  const item = currentItem.value
  const wasMarked = item.isMarked
  try {
    if (wasMarked) {
      await unmarkDetail(taskId.value, item.detailId)
      item.isMarked = false
      ElMessage.success('已取消标记')
    } else {
      await markDetail(taskId.value, item.detailId)
      item.isMarked = true
      ElMessage.success('已标记为错误')
    }
  } catch {
    item.isMarked = wasMarked
    ElMessage.error(wasMarked ? '取消标记失败' : '标记失败')
  }
}

async function downloadMarked() {
  const ids = items.value.filter(i => i.isMarked).map(i => i.detailId)
  try {
    const blob = await downloadMarkedResults(ids)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `marked_task_${taskId.value}.zip`; document.body.appendChild(a); a.click(); document.body.removeChild(a)
    URL.revokeObjectURL(url); ElMessage.success('下载成功')
  } catch { ElMessage.error('下载失败') }
}

onActivated(fetchItems)
watch(() => route.query.taskId, () => {
  items.value = []
  currentIndex.value = 0
  fetchItems()
})
</script>

<style scoped>
.review-page { max-width: 1600px; margin: 0 auto; }
.review-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.review-title-row { display: flex; align-items: center; gap: 12px; }
.page-title { font-size: 20px; font-weight: 600; color: #262626; margin: 0; }
.review-stats { display: flex; gap: 10px; }
.review-body { display: flex; flex-direction: column; gap: 20px; }
.review-images { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.image-panel { background: #fff; border-radius: 12px; border: 1px solid #f0f0f0; overflow: hidden; }
.panel-label { padding: 12px 16px; font-size: 14px; font-weight: 500; color: #595959; border-bottom: 1px solid #f5f5f5; }
.review-image { width: 100%; height: 300px; background: #fafafa; }
.no-result { width: 100%; height: 300px; display: flex; align-items: center; justify-content: center; color: #bfbfbf; font-size: 14px; }
.review-actions { display: flex; justify-content: center; gap: 20px; }
.review-info { text-align: center; color: #8c8c8c; font-size: 13px; }
.review-footer { display: flex; justify-content: center; margin-top: 20px; }
</style>
