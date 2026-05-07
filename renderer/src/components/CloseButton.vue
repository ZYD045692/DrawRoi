<template>
  <div class="close-button" @click="$emit('click')" :class="{ 'close-button--small': size === 'small', 'close-button--large': size === 'large' }">
    <span class="close-button__text">{{ text }}</span>
  </div>
</template>

<script setup lang="ts">
defineProps({
  text: {
    type: String,
    required: true
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value: string) => ['small', 'medium', 'large'].includes(value)
  }
});

defineEmits(['click']);
</script>

<style scoped>
.close-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 24px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.close-button__text {
  color: white;
  font-size: 16px;
  font-weight: 500;
  margin: 0;
  padding: 10px 20px;
  position: relative;
  z-index: 1;
}

/* 大小变体 */
.close-button--small .close-button__text {
  font-size: 14px;
  padding: 8px 16px;
  border-radius: 20px;
}

.close-button--large .close-button__text {
  font-size: 18px;
  padding: 12px 24px;
  border-radius: 28px;
}

/* 悬停效果 */
.close-button:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 点击效果 */
.close-button:active {
  transform: translateY(0);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
}

/* 焦点效果 */
.close-button:focus {
  outline: none;
  box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.3);
}

/* 渐变背景效果 */
.close-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
  transition: left 0.5s ease;
}

.close-button:hover::before {
  left: 100%;
}
</style>