<template>
  <header class="admin-header">
    <div class="header-breadcrumb">
      <el-icon class="breadcrumb-icon"><Location /></el-icon>
      <span class="breadcrumb-text">{{ pageTitle }}</span>
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { Location } from '@element-plus/icons-vue'
import { menuItems } from '@/utils/pages'

const route = useRoute()

const pageTitle = computed(() => {
  const item = menuItems.find(m => m.path === route.path || (m.matchPrefix && route.path.startsWith(m.matchPrefix)))
  return item?.title || '管理后台'
})

</script>

<style scoped>
.admin-header {
  height: 64px;
  background: #fff;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  flex-shrink: 0;
}

.header-breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #595959;
  font-size: 16px;
  font-weight: 500;
}

.breadcrumb-icon {
  color: #1890ff;
}
</style>
