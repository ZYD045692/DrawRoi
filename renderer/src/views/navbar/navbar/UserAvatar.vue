<template>
  <div>
    <div class="avatar-container" @click="toggleUserMenu">
      <div v-if="!isLoggedIn" class="avatar-content name-avatar">{{ t('auth.not-signed-in') }}</div>
      <img v-else-if="userAvatar && !avatarLoadFailed" :src="userAvatar" :alt="t('userInfo.avatarImg')" class="avatar-content avatar-img"
        referrerpolicy="no-referrer" @error="avatarLoadFailed = true" />
      <div v-else :class="['avatar-content', 'name-avatar', { 'english-name': isEnglishName }]">{{ displayName }}</div>
    </div>
    <UserInfo v-if="isLoggedIn && authStore.isUserInfoVisible" />
    <SignInSignUp v-if="!isLoggedIn && authStore.isAuthVisible" />
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { useI18n } from 'vue-i18n';
import UserInfo from './UserInfo.vue';
import SignInSignUp from './SignInSignUp.vue';

const authStore = useAuthStore();
const { t } = useI18n();
const avatarLoadFailed = ref(false);

// 计算是否已登录
const isLoggedIn = computed(() => authStore.isLoggedIn);

// 计算用户头像
const userAvatar = computed(() => {
  if (authStore.userInfo && authStore.userInfo.avatar) {
    return authStore.userInfo.avatar.replace(/&amp;/g, '&');
  }
  return null;
});

// 监听头像变化，重置加载状态
watch(userAvatar, () => {
  avatarLoadFailed.value = false;
});

// 计算是否为英文名字
const isEnglishName = computed(() => {
  if (authStore.userInfo) {
    const name = authStore.userInfo.lastName || authStore.userInfo.name || authStore.userInfo.firstName || '';
    return /^[a-zA-Z]+$/.test(name);
  }
  return false;
});

// 计算显示名字（用于头像显示）
const displayName = computed(() => {
  if (authStore.userInfo) {
    const name = authStore.userInfo.lastName || authStore.userInfo.name || authStore.userInfo.firstName || '';
    if (/^[a-zA-Z]+$/.test(name)) {
      return name.substring(0, 6);
    } else {
      return name.substring(0, 2);
    }
  }
  return '';
});

// 切换用户菜单
const toggleUserMenu = () => {
  if (isLoggedIn.value) {
    authStore.toggleUserInfo();
  } else {
    authStore.toggleAuthVisible();
  }
};
</script>

<style scoped>
/* 头像容器样式 */
.avatar-container {
  width: 36px;
  aspect-ratio: 1 / 1;
  margin-right: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: var(--animation-3s);
  position: relative;
  overflow: hidden;
  /* 移除 hover 效果 */
}

/* 移除 hover 缩放效果 */
/* .avatar-container:hover {
  transform: scale(1.1);
} */

/* 头像内容样式 */
.avatar-content {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  object-fit: cover;
  image-rendering: -webkit-optimize-contrast;
  image-rendering: crisp-edges;
}


/* 名字头像样式 */
.name-avatar {
  background-color: #d9d7d7;
  color: #333;
  font-size: 12px;
  font-weight: bold;
  padding: 0 4px;
  box-sizing: border-box;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 英文名字样式 */
.english-name {
  font-size: 10px;
}
</style>
