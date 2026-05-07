<template>
  <DetailDialog v-model="visible" width="94%">
    <template #title>{{ task?.name || t('editPage.previewTitle') }}</template>
    <template #icon>
      <Picture />
    </template>
    <template #model>{{ task?.model }}</template>
    <template #time>{{ task?.date }}</template>

    <div class="inspection-content-split" v-if="task">
      <div class="inspection-preview-section">
        <div class="preview-triplet">
          <!-- 左侧：输入预览 -->
          <div class="tactical-pair">
            <div class="tactical-box">
              <div class="task-image-box">
                <img :src="task.image1" class="task-image" alt="OPT" />
              </div>
            </div>
            <div class="tactical-box">
              <div class="task-image-box">
                <img :src="task.image2" class="task-image" alt="SAR" />
              </div>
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
              <div class="task-image-box">
                <img :src="task.result" class="task-image" alt="Result" />
              </div>
            </div>
            <div class="tactical-box result">
              <div class="task-image-box">
                <img :src="task.resultHeatmap" class="task-image" alt="Heatmap" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部操作区 -->
    <div class="dialog-footer-in-box">
      <div class="footer-actions">
        <el-button class="tech-btn ghost" @click="visible = false">{{ t('taskHistoryPage.inspection.exit')
        }}</el-button>
        <el-button type="primary" class="tech-btn primary" @click="task && onDownload(task)" v-if="task?.status === 2">
          <el-icon>
            <DownloadIcon />
          </el-icon>
          {{ t('editPage.download') }}
        </el-button>
      </div>
    </div>
  </DetailDialog>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Right, Download as DownloadIcon, Picture } from '@element-plus/icons-vue'
import type { EditTask } from '@/api/model/editTaskModel'
import DetailDialog from '@/components/DetailDialog.vue'

const { t } = useI18n()

const props = defineProps<{
  modelValue: boolean
  task: EditTask | null
  onDownload: (task: EditTask) => void
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})
</script>

<style scoped>
.inspection-content-split {
  display: flex;
  flex: 1;
  padding: 20px 0;
}

.inspection-preview-section {
  flex: 1;
}

.preview-triplet {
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
  transition: all 0.3s;
}

.tactical-box.result {
  box-shadow: 0 0 20px rgba(64, 158, 255, 0.05);
}

.tactical-box:hover {
  transform: scale(1.02);
}

.task-image-box {
  width: 100%;
  height: 100%;
  border-radius: 12px;
  overflow: hidden;
}

.task-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0.9;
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

  0%,
  100% {
    opacity: 0.4;
    transform: scale(0.9);
  }

  50% {
    opacity: 1;
    transform: scale(1.1);
    text-shadow: 0 0 10px #409eff;
  }
}

.dialog-footer-in-box {
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  justify-content: flex-end;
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
  margin-left: 12px;
}

.tech-btn.primary:hover {
  background: #fff;
  color: #000;
  transform: translateY(-1px);
  box-shadow: 0 0 20px rgba(255, 255, 255, 0.2);
}
</style>
