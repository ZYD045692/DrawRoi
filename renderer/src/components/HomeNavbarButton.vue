<template>
  <div class="navbar-option-item" :class="{ 'active': isActive }" @click="$emit('click')">
    <span class="navbar-text">
      <slot></slot>
    </span>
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
  margin: 6px;
  height: 40px;
  width: fit-content;
  display: flex;
  align-items: center;
  padding: 4px 20px;
  border-radius: 16px;
  transition: var(--animation-3s);
  cursor: pointer;
  border: 1px solid var(--background);
}

.navbar-option-item:hover {
  background-color: #fff;
  border-radius: 999px;
  transition: all var(--animation-3s);
}

.navbar-text {
  font-family: var(--navbar-font-family);
  font-size: var(--navbar-font-size);
  font-weight: var(--navbar-font-weight);
  color: var(--navbar-home-font-color);
}
</style>
