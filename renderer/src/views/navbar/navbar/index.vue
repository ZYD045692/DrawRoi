<template>
  <div class="navbar-container">
    <div class="navbar-left">
      <div class="logo-title-container" @click="goToHome">
        <AppLogo :size="32" custom-class="app-logo" />
        <div class="app-title">
          <span class="text-draw">draw</span>
          <span class="text-roi">Roi</span>
        </div>
      </div>
      <navbarItemContainer></navbarItemContainer>
    </div>
    <AuthStatus></AuthStatus>
  </div>
</template>

<script setup lang="ts">
import { defineComponent } from 'vue';
import AppLogo from '@/components/AppLogo.vue';
import { useRouter } from 'vue-router';
import navbarItemContainer from './navbar-item-container.vue';
import AuthStatus from './AuthStatus.vue';

const router = useRouter();

const goToHome = () => {
  router.push('/');
};

defineComponent({ name: 'navbar' });
</script>

<style scoped>
.navbar-container {
  position: fixed;
  /* left: 0; */
  /* top: 0; */
  /*宽度设为100%减去滚动条宽度，避免覆盖滚动条 */
  width: 100%;
  /* 避开滚动条宽度 */
  height: auto;
  display: flex;
  /* 核心2：左右两端对齐，左侧内容靠左，右侧登录注册靠右 */
  justify-content: space-between;
  align-items: center;
  background-color: rgb(0, 0, 0);
  /* opacity: 0.5; */
  padding: 14px 5px;
  margin: 0;
  box-sizing: border-box;
  /* 移除 overflow: hidden; 改为 visible，确保下拉菜单完全显示 */
  overflow: auto;
  /* border-bottom: 0 solid rgb(229, 231, 235); */
  box-shadow: 0 1px 0 rgb(229, 231, 235, 0.15);
  /* 白色边框 */
  z-index: 1000;
}

/* 左侧区域：SVG + 菜单项水平排列 */
.navbar-left {
  margin-left: 30px;
  display: flex;
  align-items: center;
  gap: 50px;
  /* SVG和菜单项之间的间距 */
}

/* Logo和标题的组合容器 */
.logo-title-container {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.logo-title-container:hover {
  transform: scale(1.05);
  /* 轻微放大 */
  opacity: 0.95;
  /* 轻微透明 */
}

.app-logo {
  flex-shrink: 0;
  height: 32px;
  width: 32px;
  transition: transform 0.3s ease;
  border-radius: 50%;
  box-sizing: border-box;
  overflow: visible !important;
  contain: content;
  color: var(--muted-white);
}



.logo-title-container:hover .app-logo {
  transform: rotate(20deg);
}


/*/* 应用标题样式 */
.app-title {
  font-family: "Nunito ExtraLight", sans-serif;
  font-size: 20px;
}

/* 标题颜色样式 */
.text-draw {
  background-image: linear-gradient(to left, #f9f9f9, #e6e6e6, #c2c2c2);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-weight: 500;
}

.text-roi {
  color: rgba(255, 255, 255, 0.9);
  font-weight: 700;
}
</style>
