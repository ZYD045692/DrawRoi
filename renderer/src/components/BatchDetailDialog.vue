<template>
  <DetailDialog v-model="visible" width="94%">
    <template #title>{{ task?.name || 'Batch Task' }}</template>
    <template #model>{{ task?.model }}</template>
    <template #time>{{ task?.date }}</template>

    <div class="inspection-content-split">
      <!-- 左侧：任务预览 -->
      <div class="inspection-preview-section">
        <div class="preview-triplet">
          <!-- 左侧：输入预览 -->
          <div class="tactical-pair">
            <div class="tactical-box">
              <div class="task-image-box" v-if="selectedEntry">
                <img :src="selectedEntry.image1" class="task-image" alt="OPT" />
              </div>
              <div v-else class="status-placeholder">{{ t('taskHistoryPage.inspection.awaiting') }}</div>
            </div>

            <div class="tactical-box">
              <div class="task-image-box" v-if="selectedEntry">
                <img :src="selectedEntry.image2" class="task-image" alt="SAR" />
              </div>
              <div v-else class="status-placeholder">{{ t('taskHistoryPage.inspection.awaiting') }}</div>
            </div>
          </div>

          <!-- 中间：指标线 -->
          <div class="action-divider">
            <div class="line"></div>
            <el-icon class="pulse-icon">
              <Right />
            </el-icon>
            <div class="line"></div>
          </div>

          <!-- 右侧：结果预览 -->
          <div class="tactical-pair">
            <div class="tactical-box result">
              <div class="task-image-box" v-if="selectedEntry">
                <img :src="selectedEntry.result" class="task-image" alt="Result" />
              </div>
              <div v-else class="status-placeholder">{{ t('taskHistoryPage.inspection.calculating') }}</div>
            </div>

            <div class="tactical-box result">
              <div class="task-image-box" v-if="selectedEntry">
                <img :src="selectedEntry.resultHeatmap" class="task-image" alt="Heatmap" />
              </div>
              <div v-else class="status-placeholder">{{ t('taskHistoryPage.inspection.calculating') }}</div>
            </div>
          </div>
        </div>

        <div class="selected-details-panel" v-if="selectedEntry">
          <div class="detail-row">
            <span class="id-tag">{{ selectedEntry.name }}</span>
            <span class="divider"></span>
            <span class="coord-tag">{{ t('taskHistoryPage.inspection.lat') }}: 39.9° N | {{
              t('taskHistoryPage.inspection.lon') }}: 116.4° E</span>
          </div>
        </div>
      </div>

      <!-- 右侧：巡检矩阵 -->
      <div class="inspection-matrix-section">
        <div class="matrix-header">
          <div class="matrix-title">
            <span class="title-text">{{ t('taskHistoryPage.inspection.title') }}</span>
            <span class="count-tag">{{ task?.details?.length || 0 }} {{ t('taskHistoryPage.inspection.units')
              }}</span>
          </div>
          <div class="legend-group">
            <div class="legend-item">
              <span class="orb success"></span>
              <span class="label">{{ t('taskHistoryPage.inspection.pass') }}: {{ completedCount }}</span>
            </div>
            <div class="legend-item">
              <span class="orb processing"></span>
              <span class="label">{{ t('taskHistoryPage.inspection.processing') || 'Processing' }}: {{ (task?.count ||
                0) - completedCount }}</span>
            </div>
          </div>
        </div>

        <div class="matrix-viewport">
          <div class="matrix-grid" :style="gridStyle">
            <div v-for="(entry, index) in task?.details" :key="index" class="tactical-cell" :class="{
              active: selectedEntry?.name === entry.name,
              locked: lockedEntry?.name === entry.name,
              success: entry.status === 2,
              processing: entry.status === 0 || entry.status === 1,
              failed: entry.status === 3
            }" :style="{ transitionDelay: `${index * 2}ms` }" @mouseenter="handleMouseEnter(entry)"
              @mouseleave="handleMouseLeave" @click="handleCellClick(entry)">
              <div class="cell-glow"></div>
              <div class="reticle v"></div>
              <div class="reticle h"></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部操作区 (现在包含在 10px 边框内) -->
    <div class="dialog-footer-in-box">
      <div class="footer-actions">
        <el-button class="tech-btn ghost" @click="visible = false">{{ t('taskHistoryPage.inspection.exit')
          }}</el-button>
        <el-button type="primary" class="tech-btn primary" @click="task && onDownload(task)" v-if="task?.status === 2">
          <el-icon>
            <DownloadIcon />
          </el-icon>
          {{ t('taskHistoryPage.inspection.export') }}
        </el-button>
      </div>
    </div>
  </DetailDialog>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Right, Download as DownloadIcon } from '@element-plus/icons-vue'
import type { BatchEditTask, BaseRecord } from '@/api/model/editTaskModel'
import DetailDialog from '@/components/DetailDialog.vue'

const { t } = useI18n()

const props = defineProps<{
  modelValue: boolean
  task: BatchEditTask | null
  onDownload: (task: BatchEditTask) => void
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const selectedEntry = ref<BaseRecord | null>(null)
const lockedEntry = ref<BaseRecord | null>(null)

// 自动初始化第一条数据并锁定
watch(() => props.task, (newVal) => {
  if (newVal && newVal.details && newVal.details.length > 0) {
    lockedEntry.value = newVal.details[0] || null
    selectedEntry.value = lockedEntry.value
  } else {
    lockedEntry.value = null
    selectedEntry.value = null
  }
})

// 处理鼠标滑入：临时预览
const handleMouseEnter = (entry: BaseRecord) => {
  selectedEntry.value = entry
}

// 处理鼠标移出：恢复到锁定的条目
const handleMouseLeave = () => {
  if (lockedEntry.value) {
    selectedEntry.value = lockedEntry.value
  }
}

// 处理点击：锁定当前条目
const handleCellClick = (entry: BaseRecord) => {
  lockedEntry.value = entry
  selectedEntry.value = entry
}

const gridStyle = computed(() => {
  const count = props.task?.details?.length || 0
  let cols = 16
  if (count > 64) cols = 20
  if (count > 128) cols = 24
  return {
    gridTemplateColumns: `repeat(${cols}, 1fr)`
  }
})

const completedCount = computed(() => {
  return props.task?.details?.filter(entry => entry.status === 2).length || 0
})
</script>

<style scoped>
.inspection-content-split {
  display: flex;
  gap: 32px;
  flex: 1;
  min-height: 0;
}

.inspection-preview-section {
  flex: 5;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.preview-triplet {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
}

.tactical-pair {
  display: flex;
  flex: 2;
  gap: 20px;
}

.tactical-box {
  flex: 1;
  aspect-ratio: 1;
  background: rgba(0, 0, 0, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 12px;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.tactical-box.result {
  box-shadow: 0 0 20px rgba(64, 158, 255, 0.05);
}

.tactical-box:hover {
  transform: scale(1.02);
}

/* 参考 task-card 的图片容器样式 - 防止图片拉伸 */
.task-image-box {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  background-color: #222;
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
}

/* 图片样式 - object-fit: cover 是关键，防止拉伸 */
.task-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0.9;
}

/* 让 tactical-box 内的图片容器填满整个 tactical-box */
.tactical-box .task-image-box {
  width: 100%;
  height: 100%;
  border-radius: 12px;
}

.status-placeholder {
  color: #666;
  font-size: 12px;
  text-align: center;
  padding: 16px;
}

/* 准星标记 (Action Divider) */
.action-divider {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  flex: 0 0 40px;
}

.action-divider .line {
  width: 1px;
  flex: 1;
  background: linear-gradient(to bottom, transparent, rgba(255, 255, 255, 0.1), transparent);
}

.pulse-icon {
  font-size: 24px;
  color: #409eff;
  animation: neon-pulse 2s infinite ease-in-out;
}

@keyframes neon-pulse {
  0% {
    opacity: 0.4;
    transform: scale(0.9);
  }

  50% {
    opacity: 1;
    transform: scale(1.1);
    text-shadow: 0 0 10px #409eff;
  }

  100% {
    opacity: 0.4;
    transform: scale(0.9);
  }
}

.selected-details-panel {
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid var(--border-color, rgba(255, 255, 255, 0.08));
  padding: 12px 24px;
  border-radius: 8px;
  display: flex;
  align-items: center;
}

.detail-row {
  display: flex;
  align-items: center;
  gap: 16px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 13px;
}

.id-tag {
  color: #eee;
  font-weight: 700;
}

.divider {
  width: 1px;
  height: 12px;
  background: #333;
}

.coord-tag {
  color: #999;
  letter-spacing: 0.5px;
}

/* 巡检矩阵 */
.inspection-matrix-section {
  flex: 4;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border-color, rgba(255, 255, 255, 0.08));
  border-radius: 12px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-height: 0;
}

.matrix-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.matrix-title {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.title-text {
  font-size: 14px;
  font-weight: 800;
  color: #eee;
  letter-spacing: 2px;
}

.count-tag {
  font-size: 11px;
  color: #409eff;
  font-weight: 700;
}

.legend-group {
  display: flex;
  gap: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  font-weight: 600;
  color: #aaa;
}

.orb {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.orb.success {
  background: #67c23a;
  box-shadow: 0 0 8px #67c23a;
}

.orb.error {
  background: #f56c6c;
  box-shadow: 0 0 8px #f56c6c;
}

.matrix-viewport {
  flex: 1;
  overflow-y: auto;
  padding: 4px;
  max-height: 20vh;
  /* 限制矩阵高度，确保页脚可见 */
}

.matrix-grid {
  display: grid;
  gap: 8px;
}

.tactical-cell {
  aspect-ratio: 1;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  position: relative;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.23, 1, 0.32, 1);
  overflow: hidden;
  opacity: 0;
  animation: cell-entrance 0.6s forwards;
}

@keyframes cell-entrance {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.tactical-cell:hover,
.tactical-cell.active,
.tactical-cell.locked {
  background: rgba(64, 158, 255, 0.2);
  border: 2px solid var(--muted-grey);
  transform: scale(1.15) rotate(5deg);
  z-index: 100;
  /* box-shadow: 0 0 15px rgba(64, 158, 255, 0.4); */
}

.tactical-cell.locked {
  border-width: 2px !important;
  /* box-shadow: 0 0 20px rgba(64, 158, 255, 0.6); */
}

.cell-glow {
  position: absolute;
  inset: 20%;
  border-radius: 50%;
  filter: blur(8px);
  opacity: 0.3;
}

.success .cell-glow {
  background: #67c23a;
  opacity: 0.6;
}

.fail .cell-glow {
  background: #f56c6c;
  opacity: 0.6;
}

/* 单元格准星 (Reticles) */
.reticle {
  position: absolute;
  background: var(--muted-grey);
  opacity: 0;
  transition: opacity 0.2s;
}

.reticle.v {
  width: 2px;
  height: 100%;
  left: 50%;
}

.reticle.h {
  height: 2px;
  width: 100%;
  top: 50%;
}

.tactical-cell.active .reticle {
  opacity: 0.8;
}

/* —— Footer & Actions —— */
.dialog-footer-in-box {
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-top: auto;
  /* 将页脚推到底部 */
}

:deep(.el-dialog__headerbtn) {
  top: 24px;
  right: 24px;
}

.tech-btn {
  height: 42px;
  padding: 0 24px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 1px;
  font-family: 'Orbitron', 'Inter', sans-serif;
  transition: all 0.3s;
}

.tech-btn.ghost {
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
}

.tech-btn.ghost:hover {
  background: #fff;
  color: #000;
  border-color: #fff;
}

.tech-btn.primary {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #eee;
  box-shadow: 0 0 10px rgba(255, 255, 255, 0.05);
}

.tech-btn.primary:hover {
  background: #fff;
  color: #000;
  transform: translateY(-1px);
  box-shadow: 0 0 20px rgba(255, 255, 255, 0.2);
}

.matrix-viewport::-webkit-scrollbar {
  width: 3px;
}

.matrix-viewport::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}
</style>
