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
        <div class="preview-triplet" v-if="previewIndex < 0">
          <div class="tactical-pair">
            <div class="tactical-box" @click="openPreview(0)">
              <div class="task-image-box">
                <el-image :src="task.image1" class="task-image" fit="cover" />
              </div>
            </div>
            <div class="tactical-box" @click="openPreview(1)">
              <div class="task-image-box">
                <el-image :src="task.image2" class="task-image" fit="cover" />
              </div>
            </div>
          </div>

          <div class="action-divider">
            <div class="line"></div>
            <el-icon class="pulse-icon">
              <Right />
            </el-icon>
            <div class="line"></div>
          </div>

          <div class="tactical-pair">
            <div class="tactical-box result" @click="openPreview(2)">
              <div class="task-image-box">
                <el-image :src="task.result" class="task-image" fit="cover" />
              </div>
            </div>
            <div class="tactical-box result" v-if="task.resultHeatmap" @click="openPreview(3)">
              <div class="task-image-box">
                <el-image :src="task.resultHeatmap" class="task-image" fit="cover" />
              </div>
            </div>
          </div>
        </div>

        <div class="preview-overlay" v-if="previewIndex >= 0" @click.self="closePreview">
          <el-icon class="preview-close" @click="closePreview">
            <Close />
          </el-icon>

          <el-icon class="nav-btn nav-prev" @click="prevImage" v-if="imageList.length > 1">
            <ArrowLeft />
          </el-icon>

          <div class="preview-image-box" :style="{ transform: `rotate(${rotateAngle}deg)` }">
            <el-image :src="imageList[previewIndex]" fit="contain" />
          </div>

          <el-icon class="nav-btn nav-next" @click="nextImage" v-if="imageList.length > 1">
            <ArrowRight />
          </el-icon>

          <div class="preview-toolbar">
            <span class="preview-counter">{{ previewIndex + 1 }} / {{ imageList.length }}</span>
            <el-icon class="tool-btn" @click="rotateCCW" title="逆时针"><RefreshLeft /></el-icon>
            <el-icon class="tool-btn" @click="rotateCW" title="顺时针"><RefreshRight /></el-icon>
          </div>
        </div>
      </div>
    </div>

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
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Right, Download as DownloadIcon, Picture, Close, ArrowLeft, ArrowRight, RefreshRight, RefreshLeft } from '@element-plus/icons-vue'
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
  set: (val) => {
    if (!val) resetPreview()
    emit('update:modelValue', val)
  }
})

const previewIndex = ref(-1)
const rotateAngle = ref(0)

const imageList = computed(() => {
  if (!props.task) return []
  return [
    props.task.image1,
    props.task.image2,
    props.task.result,
    props.task.resultHeatmap,
  ].filter(Boolean) as string[]
})

const resetPreview = () => {
  previewIndex.value = -1
  rotateAngle.value = 0
}

const openPreview = (idx: number) => {
  previewIndex.value = idx
  rotateAngle.value = 0
}

const closePreview = () => {
  resetPreview()
}

const prevImage = () => {
  if (imageList.value.length === 0) return
  rotateAngle.value = 0
  previewIndex.value = (previewIndex.value - 1 + imageList.value.length) % imageList.value.length
}

const nextImage = () => {
  if (imageList.value.length === 0) return
  rotateAngle.value = 0
  previewIndex.value = (previewIndex.value + 1) % imageList.value.length
}

const rotateCW = () => {
  rotateAngle.value += 90
}

const rotateCCW = () => {
  rotateAngle.value -= 90
}
</script>

<style scoped>
.inspection-content-split {
  display: flex;
  flex: 1;
  padding: 20px 0;
  position: relative;
}

.inspection-preview-section {
  flex: 1;
  position: relative;
}

.preview-triplet {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
}

.preview-overlay {
  position: absolute;
  inset: 0;
  z-index: 10;
  background: rgba(0, 0, 0, 0.9);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.preview-close {
  position: absolute;
  top: 12px;
  right: 16px;
  font-size: 24px;
  color: #999;
  cursor: pointer;
  z-index: 11;
  transition: all 0.3s;
}

.preview-close:hover {
  color: #fff;
  transform: rotate(90deg);
}

.preview-image-box {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  transition: transform 0.3s;
}

.preview-image-box :deep(.el-image) {
  width: 100%;
  height: 100%;
}

.preview-image-box :deep(.el-image__inner) {
  object-fit: contain;
  max-width: 100%;
  max-height: 100%;
}

.nav-btn {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  font-size: 36px;
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  z-index: 11;
  padding: 12px 8px;
  border-radius: 4px;
  transition: all 0.2s;
}

.nav-btn:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.nav-prev { left: 12px; }
.nav-next { right: 12px; }

.preview-toolbar {
  position: absolute;
  bottom: -48px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 24px;
  background: rgba(0, 0, 0, 0.6);
  padding: 6px 16px;
  border-radius: 20px;
  z-index: 11;
}

.preview-counter {
  color: #999;
  font-size: 18px;
  font-family: 'JetBrains Mono', monospace;
}

.tool-btn {
  font-size: 18px;
  color: #999;
  cursor: pointer;
  transition: all 0.2s;
}

.tool-btn:hover {
  color: #fff;
}

.tactical-pair {
  display: flex;
  flex: 2;
  gap: 20px;
}

.tactical-box {
  flex: 1;
  min-height: 200px;
  background: rgba(0, 0, 0, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 12px;
  position: relative;
  overflow: hidden;
  transition: all 0.3s;
  cursor: pointer;
}

.tactical-box.result {
  box-shadow: 0 0 20px rgba(64, 158, 255, 0.05);
}

.tactical-box:hover {
  transform: scale(1.02);
  border-color: rgba(255, 255, 255, 0.3);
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
  0%, 100% {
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
