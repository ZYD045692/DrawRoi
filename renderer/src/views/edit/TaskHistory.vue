<template>
  <div class="history-container">
    <div class="history-header">
      <h3 class="history-title">{{ t('editPage.recentTasks') }}</h3>
      <el-button link class="history-all-btn" @click="emit('view-all')">{{ t('editPage.viewAll') }}
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
          stroke-linecap="round" stroke-linejoin="round" class="history-all-icon" alt="history">
          <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path>
          <path d="M3 3v5h5"></path>
          <path d="M12 7v5l4 2"></path>
        </svg>
      </el-button>
    </div>
    <div class="history-task">
      <div v-if="!taskList || taskList.length === 0" class="history-empty">
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
          stroke-linecap="round" stroke-linejoin="round" class="history-empty-icon" alt="history">
          <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path>
          <path d="M3 3v5h5"></path>
          <path d="M12 7v5l4 2"></path>
        </svg>
        <p class="history-empty-title">{{ t('editPage.historyEmpty') }}</p>
      </div>
      <div v-else class="history-task-list" ref="scrollContainerRef">
        <TaskCard v-for="task in taskList" :key="task.id" :task="task" @delete="id => emit('delete', id)"
          @fullscreen="task => emit('fullscreen', task)" :onDownload="handleDownload" />
      </div>
    </div>
  </div>

</template>

<script setup lang="ts">
// defineProps and defineEmits are automatically available in script setup
import { ref } from 'vue'
import type { EditTask } from './index'
import { useI18n } from 'vue-i18n'
import TaskCard from '@/components/TaskCard.vue'
import { consoleLogger } from '@/utils/console'
const scrollContainerRef = ref<HTMLDivElement | null>(null)

// Props
const props = defineProps<{
  taskList: EditTask[]
  onDownload?: (task: EditTask) => void
}>()

const handleDownload = (task: EditTask) => {
  consoleLogger.info('Task', '下载点击:', task.id)
  props.onDownload?.(task)
}

// 定义滚动到顶部的方法
const scrollToTop = () => {
  if (scrollContainerRef.value) {
    scrollContainerRef.value.scrollTo({
      top: 0,
      behavior: 'smooth'  // 平滑滚动，也可直接设置 scrollTop = 0
    })
  }
}

// 暴露方法给父组件
defineExpose({
  scrollToTop
})

// Emits
const emit = defineEmits<{
  (e: 'view-all'): void
  (e: 'delete', id: number): void
  (e: 'fullscreen', task: EditTask): void
}>()

// I18n
const { t } = useI18n()
</script>

<style scoped>
.history-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  font-family: var(--navbar-font-family);
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 0;
  padding: 0;
}

.history-title {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  padding: 0 0 20px 0;
  color: var(--muted-white);
}


.history-all-btn {
  color: var(--muted-white);
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.history-all-btn:hover {
  color: var(--muted-grey) !important;
}

.history-all-icon {
  margin-left: 4px;
  width: 16px;
  aspect-ratio: 1;
}

.history-task {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.history-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  margin-top: 30px;
  color: var(--muted-white);
}

.history-empty-icon {
  color: var(--muted-white);
  width: 40px;
  height: 40px;
}

.history-empty-title {
  color: var(--muted-white);
  font-size: 18px;
}

.history-task-list {
  height: 520px;
  overflow-y: auto;
  display: block;

  /* 隐藏滚动条 - 兼容 Chrome/Safari/Edge 等 WebKit 浏览器 */
  &::-webkit-scrollbar {
    width: 0;
    background: transparent;
  }

  /* 隐藏滚动条 - 兼容 Firefox */
  scrollbar-width: none;
  /* 隐藏滚动条 - 兼容 IE/Edge 旧版 */
  -ms-overflow-style: none;
}
</style>
