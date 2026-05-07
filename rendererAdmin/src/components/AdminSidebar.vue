<template>
  <aside class="sidebar">
    <div class="sidebar-brand">
      <div class="brand-logo">
        <AppLogo :size="32" />
      </div>
      <div class="brand-text">
        <div class="brand-title">DrawROI</div>
        <div class="brand-subtitle">Admin Panel</div>
      </div>
    </div>

    <nav class="sidebar-nav">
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
    </nav>

    <div class="sidebar-profile" @click="showProfile = true">
      <div class="avatar-container">
        <img v-if="adminAvatar && !avatarLoadFailed" :src="adminAvatar" alt="头像" class="avatar-img"
          referrerpolicy="no-referrer" @error="avatarLoadFailed = true" />
        <div v-else :class="['name-avatar', { 'english-name': isEnglishName }]">{{ displayName }}</div>
      </div>
      <span class="profile-name">{{ adminAuth.adminInfo?.name || 'Admin' }}</span>
    </div>

    <AdminInfo v-if="showProfile" @close="showProfile = false" @updated="onProfileUpdated" />

    <div class="sidebar-footer">
      <div class="footer-version">v1.0.0</div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import AppLogo from '@/components/AppLogo.vue'
import { menuItems } from '@/utils/pages'
import AdminInfo from '@/components/AdminInfo.vue'
import { useAdminAuthStore } from '@/stores/adminAuth'

const adminAuth = useAdminAuthStore()
const showProfile = ref(false)
const avatarLoadFailed = ref(false)

const adminAvatar = computed(() => {
  if (adminAuth.adminInfo?.avatar) {
    return adminAuth.adminInfo.avatar.replace(/&amp;/g, '&')
  }
  return null
})

watch(adminAvatar, () => {
  avatarLoadFailed.value = false
})

const isEnglishName = computed(() => {
  const name = adminAuth.adminInfo?.name || ''
  return /^[a-zA-Z]+$/.test(name)
})

const displayName = computed(() => {
  const name = adminAuth.adminInfo?.name || ''
  if (/^[a-zA-Z]+$/.test(name)) {
    return name.substring(0, 6)
  }
  return name.substring(0, 2)
})

function onProfileUpdated() {
  avatarLoadFailed.value = false
}
</script>

<style scoped>
.sidebar {
  width: 220px;
  background: #001529;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.brand-logo {
  flex-shrink: 0;
  width: 40px;
  color: #fff;
  aspect-ratio: 1 / 1;
  overflow: visible;
}

.brand-logo :deep(svg) {
  width: 100%;
  height: 100%;
}

.brand-title {
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  line-height: 1.2;
}

.brand-subtitle {
  color: rgba(255, 255, 255, 0.45);
  font-size: 14px;
  line-height: 1.2;
}

.sidebar-nav {
  flex: 1;
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 6px;
  text-decoration: none;
  color: rgba(255, 255, 255, 0.65);
  font-size: 16px;
  transition: all 0.2s;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
}

.nav-item.active {
  background: #1890ff;
  color: #fff;
  font-weight: 500;
}

.nav-item .el-icon {
  font-size: 18px;
}

.sidebar-profile {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  margin: 0 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.sidebar-profile:hover {
  background: rgba(255, 255, 255, 0.05);
}

.avatar-container {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  overflow: hidden;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.name-avatar {
  width: 100%;
  height: 100%;
  background-color: #d9d7d7;
  color: #333;
  font-size: 14px;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.name-avatar.english-name {
  font-size: 12px;
}

.profile-name {
  color: rgba(255, 255, 255, 0.85);
  font-size: 18px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.footer-version {
  color: rgba(255, 255, 255, 0.35);
  font-size: 14px;
  text-align: center;
}
</style>
