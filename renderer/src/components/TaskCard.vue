<template>
  <div class="task-card">
    <div class="task-border-top" :class="{ active: task.status === 0 || task.status === 1 }"></div>
    <div class="task-header">
      <span class="task-time">{{ task.date }}</span>
      <span class="task-status" :class="{ processing: task.status === 0 || task.status === 1, failed: task.status === 3 }">
        <el-icon v-if="task.status === 2">
          <Check />
        </el-icon>
        <el-icon v-else-if="task.status === 3">
          <Close />
        </el-icon>
        <el-icon v-else class="is-loading">
          <Loading />
        </el-icon>
        {{ task.status === 2 ? t('editPage.completed') : task.status === 3 ? (t('editPage.failed') || 'Failed') : (t('editPage.processing') || 'Processing') }}
      </span>
    </div>

    <div class="task-images-row">
      <div class="task-image-box">
        <img :src="task.image1" class="task-image" alt="OPT Source" />
      </div>
      <div class="task-image-box">
        <img :src="task.image2" class="task-image" alt="SAR Source" />
      </div>
      <el-icon class="arrow-icon">
        <Right />
      </el-icon>
      <div class="task-image-box" :class="{ processing: task.status === 0 || task.status === 1 }">
        <img v-if="task.result && task.status === 2" :src="task.result" class="task-image" alt="Task Result" />
        <div class="image-actions" v-if="task.status === 2">
          <button class="img-btn" @click="task.result && emit('fullscreen', task)">
            <el-icon>
              <FullScreen />
            </el-icon>
          </button>
          <button class="img-btn" @click="handleDownloadClick">
            <el-icon>
              <Download />
            </el-icon>
          </button>
        </div>
      </div>
    </div>

    <div class="task-footer" v-if="task.status === 2 || task.status === 3">
      <el-button link class="delete-btn" @click="task.id && emit('delete', task.id)">
        <el-icon>
          <Delete />
        </el-icon>
      </el-button>
    </div>
    <div class="task-footer" v-else>
      <el-button link class="delete-btn-disabled">
        <el-icon>
          <Delete />
        </el-icon>
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Check, FullScreen, Download, Delete, Right, Loading, Close } from '@element-plus/icons-vue'
import type { EditTask } from '@/api/model/editTaskModel'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const props = defineProps<{
  task: EditTask
  onDownload?: (task: EditTask) => void
}>()

const handleDownloadClick = () => {
  console.log('TaskCard download clicked, Task ID:', props.task.id)
  if (props.task.result && props.onDownload) {
    props.onDownload(props.task)
  } else {
    console.warn('TaskCard download aborted: result or onDownload missing', {
      url: props.task.result,
      hasOnDownload: !!props.onDownload
    })
  }
}

const emit = defineEmits<{
  (e: 'delete', id: number): void
  (e: 'fullscreen', task: EditTask): void
}>()
</script>

<style scoped>
.task-card {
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

.task-border-top {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: .25rem;
  background-color: transparent;
  background-image: linear-gradient(to right, #ffffff66, #ffffff, #ffffff66);

}

.task-border-top.active {
  background-image: #fff;
  background-size: 200% 100%;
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


.task-header {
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
  gap: 4px;
}

.task-status.processing {
  color: rgba(255, 255, 255, 0.9);
}

.task-images-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.arrow-icon {
  font-size: 20px;
  color: var(--muted-grey);
  margin: 0 4px;
}

.task-image-box {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  background-color: #222;
  width: 120px;
  height: 120px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.task-image-box.processing {
  background-color: #1a1a1a;
  border: 1px dashed #444;
}

.task-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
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
  ;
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

.task-footer {
  display: flex;
  border-top: 1px solid rgba(255, 255, 255, 0.03);
  margin: 0;
  padding: 0;
}

.delete-btn {
  color: #a43636;
  margin-left: auto;
}

.delete-btn:hover {
  color: #f56c6c;
}

.delete-btn-disabled {
  color: transparent !important;
  margin-left: auto;
}
</style>
