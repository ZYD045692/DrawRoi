<template>
  <div class="task-history-card">
    <!-- 顶部状态边框 (与 TaskCard 一致) -->
    <div class="task-history-border-top" :class="[statusClass, { active: task.status === 0 || task.status === 1 }]">
    </div>

    <div class="task-history-header">
      <span class="task-time">{{ task.date }}</span>
      <span class="task-status" :class="statusClass">
        <el-icon v-if="task.status === 2">
          <Check />
        </el-icon>
        <el-icon v-else-if="task.status === 3">
          <Close />
        </el-icon>
        <el-icon v-else class="is-loading">
          <Loading />
        </el-icon>
        {{ task.status === 2 ? t('editPage.completed') : task.status === 3 ? t('editPage.failed') :
          t('editPage.processing') }}
      </span>
    </div>

    <!-- 核心内容区域 -->
    <div class="task-history-body">
      <div v-if="task.taskType === 'single'" class="task-images-row">
        <div class="task-image-box">
          <img :src="task.image1" class="task-image" alt="OPT Source" />
        </div>
        <div class="task-image-box">
          <img :src="task.image2" class="task-image" alt="SAR Source" />
        </div>
        <el-icon class="arrow-icon">
          <Right />
        </el-icon>
        <div class="task-image-box"
          :class="{ 'is-empty': !task.result || task.status === 0 || task.status === 1 || task.status === 3 }">
          <img v-if="task.result && task.status === 2" :src="task.result" class="task-image" alt="Task Result" />
          <div v-else class="status-placeholder">
            <el-icon class="is-loading">
              <Loading />
            </el-icon>
          </div>
        </div>
      </div>

      <!-- 批量任务：文件夹风格 -->
      <div v-else class="batch-content-row">
        <div class="batch-icon-orb">
          <el-icon>
            <Files />
          </el-icon>
        </div>
        <div class="batch-info">
          <div class="batch-name" :title="task.name">{{ task.name }}</div>
          <div class="batch-meta">
            <span class="label">{{ t('taskHistoryPage.meta.count') }}:</span>
            <span class="value">{{ task.count }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="task-history-footer">
      <div class="footer-left">
        <span class="model-tag">
          <span class="label">{{ t('taskHistoryPage.meta.model') }}:</span>
          <span class="value">{{ task.model }}</span>
        </span>
      </div>
      <div class="footer-actions" v-if="task.status !== 0 && task.status !== 1">
        <el-button v-if="task.status === 2" size="small" class="tech-action-btn" @click="handleDownloadClick">
          <el-icon>
            <Download />
          </el-icon>
          {{ t('editPage.download') }}
        </el-button>
        <el-button size="small" class="tech-action-btn" @click="emit('view-details', task)">
          <el-icon>
            <ZoomIn />
          </el-icon>
          {{ t('taskHistoryPage.actions.details') }}
        </el-button>

        <el-button size="small" class="tech-action-btn delete-btn" @click="emit('delete', task.id)">
          <el-icon>
            <Delete />
          </el-icon>
          {{ t('editPage.delete') }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  Right, Download, Loading,
  Files, ZoomIn, Check, Close, Delete
} from '@element-plus/icons-vue'
import type { EditTask, BatchEditTask } from '@/api/model/editTaskModel'

const { t } = useI18n()

const props = defineProps<{
  task: EditTask | BatchEditTask
}>()
const emit = defineEmits<{
  (e: 'fullscreen', url: string): void
  (e: 'download', task: EditTask): void
  (e: 'download-batch', task: BatchEditTask): void
  (e: 'view-details', task: EditTask | BatchEditTask): void
  (e: 'delete', id: number): void
}>()

const handleDownloadClick = () => {
  if (props.task.taskType === 'batch') {
    emit('download-batch', props.task)
  } else {
    emit('download', props.task)
  }
}

const statusClass = computed(() => ({
  completed: props.task.status === 2,
  processing: props.task.status === 0 || props.task.status === 1,
  failed: props.task.status === 3
}))
</script>

<style scoped>
.task-history-card {
  position: relative;
  overflow: hidden;
  border-radius: 0.5rem;
  border: 1px solid hsl(240 3.7% 15.9% / 0.5);
  background-color: hsl(240 10% 3.9%);
  color: hsl(0 0% 98%);
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: var(--navbar-font-family);
}

.task-history-card:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
}

/* 顶部状态条 */
.task-history-border-top {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 0.25rem;
  background-color: transparent;
  background-image: linear-gradient(to right, #ffffff66, #ffffff, #ffffff66);
}

.task-history-border-top.processing {
  background-size: 200% 100%;
}

.task-history-border-top.active {
  animation: border-loading 1.5s linear infinite;
}

@keyframes border-loading {
  0% {
    background-position: 200% 0;
  }

  100% {
    background-position: -200% 0;
  }
}

/* 头部布局 */
.task-history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.task-time {
  font-size: 13px;
  color: var(--muted-grey);
}

.task-status {
  background-color: rgba(250, 250, 250, 0.2);
  color: var(--muted-white);
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 6px;
  letter-spacing: 0.5px;
}

.task-status.processing {
  color: rgba(255, 255, 255, 0.9);
}

/* 内容区域汇总 */
.task-history-body {
  flex: 1;
}

/* Single Mode: 三元组图片样式 */
.task-images-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.task-image-box {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  background-color: #111;
  flex: 1;
  aspect-ratio: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  border: 1px solid rgba(255, 255, 255, 0.03);
}

.task-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.arrow-icon {
  font-size: 16px;
  color: #333;
}

.image-actions {
  position: absolute;
  bottom: 8px;
  left: 8px;
  right: 8px;
  display: flex;
  justify-content: space-between;
  opacity: 0;
  transition: opacity 0.2s;
}

.task-image-box:hover .image-actions {
  opacity: 1;
}

.img-btn {
  background-color: rgba(0, 0, 0, 0.6);
  color: var(--muted-grey);
  border: none;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s;
}

.img-btn:hover {
  background-color: rgba(0, 0, 0, 0.8);
  color: var(--muted-white);
}

/* Batch Mode: 文件夹样式 */
.batch-content-row {
  display: flex;
  align-items: center;
  gap: 20px;
  background: rgba(255, 255, 255, 0.02);
  padding: 16px;
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.03);
}

.batch-icon-orb {
  width: 48px;
  height: 48px;
  background: rgba(255, 255, 255, 0.05);
  color: var(--muted-white);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  border: 1px solid rgba(255, 255, 255, 0.03);
}

.batch-info {
  flex: 1;
  min-width: 0;
}

.batch-name {
  color: #eee;
  font-size: 15px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 4px;
}

.batch-meta {
  display: flex;
  gap: 6px;
  font-size: 13px;
  font-family: 'JetBrains Mono', monospace;
}

.batch-meta .label {
  color: #555;
}

.batch-meta .value {
  color: var(--muted-white);
  font-weight: 700;
}

/* 底部区域 */
.task-history-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 4px;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.03);
}

.model-tag {
  font-size: 12px;
  display: flex;
  gap: 6px;
}

.model-tag .label {
  color: #444;
}

.model-tag .value {
  color: #999;
  font-weight: 600;
}

.footer-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.tech-action-btn {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #fff;
  font-size: 11px;
  font-weight: 800;
  height: 36px;
  padding: 0 16px;
  border-radius: 4px;
  font-family: 'Orbitron', sans-serif;
  transition: all 0.3s;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
}

.tech-action-btn :deep(.el-icon) {
  margin-right: 6px;
  /* Reset any potential vertical offset */
  display: inline-flex;
  align-items: center;
}

.tech-action-btn :deep(span) {
  display: inline-flex;
  align-items: center;
}

.tech-action-btn:hover {
  background: #fff;
  color: #000;
  border-color: #fff;
}

.download-all-btn {
  color: #666;
  font-size: 18px;
}

.download-all-btn:hover {
  color: #fff !important;
}

.is-loading {
  animation: rotate 2s linear infinite;
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}
</style>
