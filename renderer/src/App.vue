<template>
  <div class="main">
    <navbar></navbar>
    <div class="main-content">
      <router-view v-slot="{ Component, route }">
        <keep-alive v-if="route.meta.keepAlive">
          <component :is="Component" :key="route.path" />
        </keep-alive>
        <component :is="Component" v-else :key="route.path" />
      </router-view>
    </div>
  </div>
</template>

<script setup lang="ts">
import navbar from '@/views/navbar/index.vue'
</script>

<style scoped>
.main {
  position: absolute;
  flex-direction: column;
  inset: 0;
  display: flex;
  width: 100%;
  height: 100%;
  justify-content: flex-start;
  /* border: 2px solid red; */
  box-sizing: border-box;
  align-items: center;
  overflow: auto;
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>
