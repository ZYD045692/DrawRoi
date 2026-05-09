<template>
  <div class="user-info-overlay" @click="closeUserInfo">
    <div class="user-info-container" @click.stop>
      <div class="user-info-card">
        <!-- 顶部 -->
        <div class="user-info-top">
          <h2 class="user-info-title">{{ t('userInfo.title') }}</h2>
        </div>

        <!-- 中间部分 -->
        <div class="user-info-middle">
          <!-- 左边头像 -->
          <div class="user-avatar-section">
            <img v-if="userForm.avatar && !avatarLoadFailed" :src="userForm.avatar" :alt="t('userInfo.avatarImg')" class="user-avatar"
              referrerpolicy="no-referrer" @error="avatarLoadFailed = true" />
            <div v-else :class="['user-avatar-placeholder', { 'english-name': isEnglishName }]">{{ displayName }}</div>
          </div>

          <!-- 右边用户信息 -->
          <div class="user-info-form">
            <el-form label-position="top">
              <el-form-item>
                <el-input v-model="userForm.email" :placeholder="t('userInfo.placeholder.email')" :disabled="true"
                  class="disabled-input" />
              </el-form-item>
              <el-form-item>
                <el-input v-model="userForm.name" :placeholder="t('userInfo.placeholder.username')" />
              </el-form-item>
              <el-form-item>
                <el-input v-model="userForm.avatar" :placeholder="t('userInfo.placeholder.avatar')" />
              </el-form-item>
            </el-form>
          </div>
        </div>

        <!-- 下部 -->
        <div class="user-info-bottom">
          <div class="user-info-actions">
            <el-button class="custom-button update-button" @click="updateUserInfo">
              <img src="@/assets/update.svg" :alt="t('userInfo.button.update')" class="button-icon" />
              {{ t('userInfo.button.update') }}
            </el-button>
            <el-button class="custom-button signout-button" @click="signout">
              <img src="@/assets/signout.svg" :alt="t('userInfo.button.signout')" class="button-icon" />
              {{ t('userInfo.button.signout') }}
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { useI18n } from 'vue-i18n';
import type { UserInfo } from '@/api/model/userInfoModel';
import { logout, updateCurrentUser } from '@/api/service';
import { consoleLogger } from '@/utils/console';
import { useMessage } from '@/utils/message';

const msg = useMessage()
const authStore = useAuthStore();
const { t } = useI18n();
const avatarLoadFailed = ref(false);

// 用户表单数据，直接使用 UserInfo 类型
const userForm = ref<UserInfo>({
  id: '',
  name: '',
  firstName: '',
  lastName: '',
  email: '',
  avatar: ''
});

// 监听头像链接变化，重置加载状态
watch(() => userForm.value.avatar, () => {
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

// 监听用户信息变化，更新表单数据
watch(() => authStore.userInfo, (newUserInfo) => {
  if (newUserInfo) {
    userForm.value = {
      id: newUserInfo.id || '',
      name: newUserInfo.name || '',
      firstName: '',
      lastName: '',
      email: newUserInfo.email || '',
      avatar: newUserInfo.avatar || ''
    };
    avatarLoadFailed.value = false;
  }
}, { immediate: true });

// 更新用户信息
const updateUserInfo = async () => {
  try {
    const params = {
      name: userForm.value.name || undefined,
      avatar: userForm.value.avatar || undefined,
    }
    consoleLogger.info('User', '更新用户参数:', params)
    const updated = await updateCurrentUser(params)
    consoleLogger.success('User', '更新成功')
    authStore.signin(updated)
    msg.success('更新成功')
  } catch (err: unknown) {
    consoleLogger.error('User', '更新失败', err)
    msg.error(err instanceof Error ? err.message : '更新失败')
  }
};

// 登出
const signout = async () => {
  try {
    await logout()
  } catch {
    // 忽略退出接口错误
  } finally {
    consoleLogger.info('Auth', '退出登录');
    authStore.signout();
  }
};

// 关闭用户信息
const closeUserInfo = () => {
  authStore.closeUserInfo();
};
</script>

<style scoped>
.user-info-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  white-space: normal;
}

.user-info-container {
  width: 600px;
  max-width: 600px;
  min-width: 0;
  background-color: white;
  border-radius: 8px;
  box-shadow: 2px 6px rgba(0, 0, 0, 0.1);
  padding: 30px 50px;
  z-index: 10000;
  white-space: normal;
  overflow: hidden;
}

/* 顶部 */
.user-info-top {
  text-align: left;
  margin-bottom: 40px;
  /* 顶部与中间部分的间隔 */
}

.user-info-title {
  font-size: 24px;
  font-weight: bold;
  margin: 0;
}

/* 中间部分 */
.user-info-middle {
  display: flex;
  gap: 40px;
  /* 左边头像与右边表单的间隔 */
  margin-bottom: 40px;
  /* 中间与下部的间隔 */
  align-items: center;
  /* 垂直居中对齐，确保头像圆心和输入框中心在同一水平线上 */
}

.user-avatar-section {
  flex-shrink: 0;
}

.user-avatar {
  width: 200px;
  height: 200px;
  border-radius: 50%;
  object-fit: cover;
}

.user-avatar-placeholder {
  width: 200px;
  height: 200px;
  border-radius: 50%;
  background-color: #d9d7d7;
  color: #333;
  font-size: 36px;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;
  box-sizing: border-box;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 英文名字样式 */
.user-avatar-placeholder.english-name {
  font-size: 36px;
}

.user-info-form {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 0;
  margin: 0;
}

/* 下部 */
.user-info-bottom {
  margin-top: 20px;
}

.user-info-actions {
  display: flex;
  justify-content: flex-end;
  /* 靠右对齐 */
  gap: 16px;
  /* 设置按钮之间的间距 */
}

/* 输入框样式设置 - 修复光标位置问题 */
:deep(.el-input) {
  --el-input-height: 36px;
  --input-active-color: #4a9eff;
  --input-hover-color: #b3d8ff;
}

/* 统一表单项目的间距 */
:deep(.el-form-item) {
  margin-bottom: 16px !important;
  /* 统一设置表单项目的底部间距 */
}

/* 确保第一个和最后一个表单项目与容器的距离一致 */
:deep(.el-form-item:first-child) {
  margin-top: auto !important;
}

:deep(.el-form-item:last-child) {
  margin-bottom: auto !important;
}

:deep(.el-input__wrapper) {
  border-radius: 12px !important;
  /* 统一圆角 */
  box-shadow: 0 0 0 1px #dcdfe6 inset !important;
  transition: all 0.3s ease;
  background-color: #ffffff !important;
  padding: 3px 15px !important;
  /* 统一内边距 */
  height: 36px !important;
  /* 固定高度 */
}

:deep(.el-input__inner) {
  border-radius: 12px !important;
  /* 与wrapper保持一致 */
  color: #333333 !important;
  height: 100% !important;
  /* 填充整个高度 */
  line-height: 36px !important;
  /* 与高度匹配 */
  padding: 0 !important;
  /* 移除内边距，由wrapper控制 */
  caret-color: transparent !important;
}

/* 确保placeholder垂直居中 */
:deep(.el-input__inner::placeholder) {
  line-height: 36px !important;
  font-size: 14px;
}

/* 普通输入框激活效果 */
:deep(.el-input__wrapper.is-focus),
:deep(.el-input__wrapper:focus),
:deep(.el-input__wrapper:focus-within) {
  box-shadow: 0 0 0 1.5px #4a9eff inset !important;
  border-color: #4a9eff !important;
  background-color: #ffffff !important;
}

/* 普通输入框的悬停效果 */
:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 2px #b3d8ff inset !important;
  border-color: #b3d8ff !important;
}

/* 禁用输入框样式 */
:deep(.disabled-input .el-input__wrapper),
:deep(.disabled-input .el-input__wrapper.is-disabled),
:deep(.disabled-input.is-disabled .el-input__wrapper),
:deep(.el-input.is-disabled .el-input__wrapper) {
  background-color: #ffffff !important;
  box-shadow: 0 0 0 1px #dcdfe6 inset !important;
  cursor: default !important;
}

/* 禁用框的激活效果 */
:deep(.disabled-input .el-input__wrapper.is-focus),
:deep(.disabled-input .el-input__wrapper:focus),
:deep(.disabled-input .el-input__wrapper:focus-within),
:deep(.el-input.is-disabled .el-input__wrapper.is-focus),
:deep(.el-input.is-disabled .el-input__wrapper:focus),
:deep(.el-input.is-disabled .el-input__wrapper:focus-within) {
  box-shadow: 0 0 0 1.5px #4a9eff inset !important;
  border-color: #4a9eff !important;
  background-color: #ffffff !important;
  outline: none !important;
}

/* 禁用框的悬停效果 */
:deep(.disabled-input .el-input__wrapper:hover),
:deep(.el-input.is-disabled .el-input__wrapper:hover) {
  box-shadow: 0 0 0 2px #b3d8ff inset !important;
  border-color: #b3d8ff !important;
  background-color: #ffffff !important;
}

/* 禁用输入框的文字样式 */
:deep(.disabled-input .el-input__inner),
:deep(.disabled-input .el-input__inner:disabled),
:deep(.disabled-input .el-input__inner[disabled]),
:deep(.el-input.is-disabled .el-input__inner) {
  color: #333333 !important;
  -webkit-text-fill-color: #333333 !important;
  opacity: 1 !important;
  background-color: transparent !important;
  line-height: 36px !important;
  /* 保持一致 */
}

/* 确保禁用框仍然可以接收焦点事件 */
:deep(.disabled-input .el-input__inner) {
  caret-color: transparent !important;
  pointer-events: auto !important;
}

/* 按钮图标样式 */
.button-icon {
  width: 16px;
  height: 16px;
  margin-right: 8px;
  vertical-align: middle;
}

/* 自定义按钮样式 */
:deep(.custom-button) {
  /* 按钮大小 */
  height: 40px;
  /* 可以调整按钮高度 */
  padding: 16px 16px;
  /* 可以调整按钮内边距 */
  border-radius: 8px;
  /* 可以调整按钮圆角 */

  /* 文字样式 */
  font-size: 16px;
  /* 可以调整文字大小 */
  font-weight: 500;

  /* 布局 */
  display: flex;
  align-items: center;
  justify-content: center;
  /* 过渡效果 */
  transition: all 0.3s ease;
}

/* 按钮图标样式 */
:deep(.custom-button .button-icon) {
  width: 20px;
  /* 可以调整图标宽度 */
  height: 20px;
  /* 可以调整图标高度 */
  margin-right: 4px;
  flex-shrink: 0;
}

/* 更新按钮样式 */
:deep(.update-button) {
  background-color: #626aef !important;
  border-color: #626aef !important;
  color: white !important;
}

/* 登出按钮样式 */
:deep(.signout-button) {
  background-color: #F56C6C !important;
  border-color: #F56C6C !important;
  color: white !important;
}

/* 按钮悬停效果 */
:deep(.custom-button:hover) {
  opacity: 0.9;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

/* 按钮图标样式调整 */
:deep(.update-button .button-icon),
:deep(.signout-button .button-icon) {
  filter: brightness(0) invert(1);
  /* 确保图标在彩色背景上显示为白色 */
}
</style>
