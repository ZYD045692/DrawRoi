<template>
  <homenavbar v-if="$route.path === '/'" />
  <navbar v-else />
</template>

<script setup lang="ts">
import { defineComponent, watch, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import homenavbar from './homenavbar/index.vue';
import navbar from './navbar/index.vue';

const route = useRoute();

// 设置navbar高度的CSS变量
const setNavbarHeight = () => {
  const height = route.path === '/' ? '90px' : '68px';
  document.documentElement.style.setProperty('--navbar-height', height);
};

// 路由变化时更新
watch(
  () => route.path,
  () => {
    setNavbarHeight();
  }
);

// 组件挂载时初始化
onMounted(() => {
  setNavbarHeight();
});

defineComponent({ name: 'navbar' });
</script>
