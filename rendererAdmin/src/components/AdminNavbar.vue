<template>
  <div class="admin-navbar">
    <div class="navbar-brand">
      <AppLogo :size="24" custom-class="brand-icon" />
      <span class="brand-text">DrawROI Admin</span>
    </div>
    <div class="navbar-menu">
      <router-link
        v-for="item in menuItems"
        :key="item.path"
        :to="item.path"
        class="nav-item"
        :class="{ active: $route.path === item.path || (item.matchPrefix && $route.path.startsWith(item.matchPrefix)) }"
      >
        <el-icon><component :is="item.icon" /></el-icon>
        <span>{{ item.title }}</span>
      </router-link>
    </div>
    <div class="navbar-right">
      <span v-if="adminAuth.adminInfo" class="admin-name">
        {{ adminAuth.adminInfo.name }}
      </span>
      <el-button type="danger" size="small" @click="handleLogout">
        <el-icon><SwitchButton /></el-icon>
        退出
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAdminAuthStore } from '@/stores/adminAuth'
import { adminLogout } from '@/api/service'
import { SwitchButton } from '@element-plus/icons-vue'
import AppLogo from '@/components/AppLogo.vue'
import { menuItems } from '@/utils/pages'

const router = useRouter()
const adminAuth = useAdminAuthStore()

async function handleLogout() {
  try {
    await adminLogout()
  } catch {
    // ignore
  } finally {
    adminAuth.signout()
    router.push('/login')
  }
}
</script>

<style scoped>
.admin-navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 24px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
}

.navbar-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
}

.brand-icon {
  width: 24px;
  height: 22px;
  color: #409eff;
}

.navbar-menu {
  display: flex;
  gap: 8px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: 6px;
  text-decoration: none;
  color: #606266;
  font-size: 14px;
  transition: all 0.2s;
}

.nav-item:hover {
  background: #f5f7fa;
  color: #409eff;
}

.nav-item.active {
  background: #ecf5ff;
  color: #409eff;
  font-weight: 500;
}

.navbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.admin-name {
  font-size: 14px;
  color: #606266;
}
</style>
