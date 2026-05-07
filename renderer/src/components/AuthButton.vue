<template>
  <button class="auth-button" @click="$emit('click')"
    :class="{ 'auth-button--small': size === 'small', 'auth-button--large': size === 'large' }">
    <img :src="iconPath" :alt="alt" class="auth-button__icon" />
    <span class="auth-button__text">{{ text }}</span>
  </button>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps({
  icon: {
    type: String,
    required: true
  },
  text: {
    type: String,
    required: true
  },
  alt: {
    type: String,
    default: ''
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value: string) => ['small', 'medium', 'large'].includes(value)
  }
});

defineEmits(['click']);

const iconPath = computed(() => {
  if (props.icon.startsWith('@/')) {
    // 处理 '@/' 开头的路径
    return new URL(props.icon.replace('@/', '../'), import.meta.url).href;
  }
  return props.icon;
});
</script>

<style scoped>
.auth-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  background: white;
  color: #333;
  border: 2px solid #e0e0e0;
  border-radius: 24px;
  padding: 14px 28px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.auth-button__icon {
  width: 20px;
  height: 20px;
  object-fit: contain;
  position: relative;
  z-index: 1;
}

.auth-button__text {
  font-size: 16px;
  font-weight: 600;
  position: relative;
  z-index: 1;
}

/* 大小变体 */
.auth-button--small {
  padding: 10px 20px;
  font-size: 14px;
}

.auth-button--small .auth-button__icon {
  width: 16px;
  height: 16px;
}

.auth-button--large {
  padding: 18px 36px;
  font-size: 18px;
}

.auth-button--large .auth-button__icon {
  width: 24px;
  height: 24px;
}

/* 悬停效果 */
.auth-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
  border-color: #4caf50;
  color: #4caf50;
}

/* 点击效果 */
.auth-button:active {
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 焦点效果 */
.auth-button:focus {
  outline: none;
  box-shadow: 0 0 0 4px rgba(76, 175, 80, 0.2);
}

/* 脉冲效果 */
.auth-button::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: rgba(76, 175, 80, 0.1);
  transform: translate(-50%, -50%);
  transition: width 0.6s, height 0.6s;
}

.auth-button:active::after {
  width: 300px;
  height: 300px;
}
</style>
