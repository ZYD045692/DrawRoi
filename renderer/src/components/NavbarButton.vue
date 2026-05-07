<template>
  <div class="navbar-option-item" :class="{ 'active': isActive }" @click="$emit('click')">
    <span class="navbar-text">
      <slot></slot>
    </span>
    <span class="navbar-bottom"></span>
  </div>
</template>

<script setup lang="ts">
defineProps({
  isActive: {
    type: Boolean,
    default: false
  }
});

defineEmits(['click']);
</script>

<style scoped>
.navbar-option-item {
  position: relative;
  height: auto;
  width: fit-content;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 4px 20px;
  transition: var(--animation-3s);
  cursor: pointer;
}

.navbar-text {
  font-family: var(--navbar-font-family);
  font-size: var(--navbar-font-size);
  font-weight: var(--navbar-font-weight);
  color: var(--navbar-font-color);
  transition: color var(--animation-3s);
}

.navbar-text:hover {
  color: #fff;
}

.navbar-bottom {
  position: absolute;
  left: 0;
  bottom: -10px;
  width: 100%;
  height: 2px;
  background: var(--navbar-title-font-color-to-right);
  transform: scaleX(0);
  transform-origin: left center;
  transition: transform var(--animation-7s);
}

.navbar-option-item:hover .navbar-bottom {
  transform: scaleX(1);
}
</style>
