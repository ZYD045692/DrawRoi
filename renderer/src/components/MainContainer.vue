<template>
  <div class="main">
    <Starfield>
      <div class="content-container">
        <slot></slot>
      </div>
    </Starfield>
  </div>
</template>

<script setup lang="ts">
import Starfield from './Starfield.vue';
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
  box-sizing: border-box;
  align-items: center;
  overflow: auto;
  -ms-overflow-style: none;
  scrollbar-width: none;
  background-color: transparent;
  /* dark theme background handled by Starfield */
  color: #ffffff;
}

/* 隐藏 WebKit 浏览器的滚动条 */
.main::-webkit-scrollbar {
  display: none;
}

/* 内容容器 */
.content-container {
  margin-top: var(--navbar-height, 60px);
  width: 100%;
  height: fit-content;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40px 20px;
}
</style>
