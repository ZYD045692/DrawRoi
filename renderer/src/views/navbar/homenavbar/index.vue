<template>
  <div :class="['navbar-container', { 'navbar-hidden': isHidden }]">
    <div class="navbar-left">
      <div class="logo-title-container" @click="goToHome">
        <AppLogo :size="32" custom-class="app-logo" />
        <div class="app-title"><span class="text-draw">draw</span><span class="text-roi">Roi</span></div>
      </div>
      <navbarItemContainer></navbarItemContainer>
    </div>
    <!-- <AuthStatus></AuthStatus> -->
  </div>
</template>

<script setup lang="ts">
import { defineComponent, ref, onMounted, onUnmounted } from 'vue';
import AppLogo from '@/components/AppLogo.vue';
import { useRouter } from 'vue-router';
import navbarItemContainer from './navbar-item-container.vue';
// import AuthStatus from './AuthStatus.vue';

const router = useRouter();

const goToHome = () => {
  router.push('/');
};

const isHidden = ref(false);
let lastScrollY = 0;

const handleScroll = (e: Event) => {
  const target = e.target as HTMLElement | Document;
  let currentScrollY = 0;

  if (target === document || (target as unknown) === window) {
    currentScrollY = window.scrollY;
  } else {
    // Check if the scrolling element is a major container
    const el = target as HTMLElement;
    if (el.clientHeight < 400) return; // Ignore small scrolling areas
    currentScrollY = el.scrollTop;
  }

  if (currentScrollY <= 60) {
    isHidden.value = false;
  } else if (currentScrollY > lastScrollY) {
    isHidden.value = true;
  } else {
    isHidden.value = false;
  }
  lastScrollY = currentScrollY <= 0 ? 0 : currentScrollY;
};

onMounted(() => {
  lastScrollY = 0;
  // Use capturing phase (true) to catch scroll events from any nested scrollable container
  window.addEventListener('scroll', handleScroll, true);
});

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll, true);
});

defineComponent({ name: 'homenavbar' });
</script>

<style scoped>
.navbar-container {
  position: fixed;
  /* left: 0; */
  /* top: 0; */
  /*宽度设为100%减去滚动条宽度，避免覆盖滚动条 */
  width: calc(100% - 20px);
  /* 避开滚动条宽度 */
  height: auto;
  display: flex;
  /* 核心2：左右两端对齐，左侧内容靠左，右侧登录注册靠右 */
  justify-content: space-between;
  align-items: center;
  background-color: rgba(255, 255, 255, .6);
  /* opacity: 0.5; */
  padding: 13px;
  top: 8px;
  border-radius: 40px;
  box-sizing: border-box;
  /* 移除 overflow: hidden; 改为 visible，确保下拉菜单完全显示 */
  overflow: auto;
  z-index: 1000;
  transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1);
}

.navbar-hidden {
  transform: translateY(calc(-100% - 20px));
}

/* 左侧区域：SVG + 菜单项水平排列 */
.navbar-left {
  margin-left: 30px;
  display: flex;
  align-items: center;
  gap: 100px;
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

/* 防止SVG被压缩 */
.app-logo {
  flex-shrink: 0;
  height: 36px;
  aspect-ratio: 1 / 1;
  transition: transform 0.3s ease;
  color: black;
}

.logo-title-container:hover .app-logo {
  transform: rotate(20deg);
}



/*/* 应用标题样式 */
.app-title {
  font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  font-size: 24px;
  font-weight: 600;
}

/* 标题颜色样式 */
.text-draw {
  color: #333333;
}

.text-roi {
  color: grey;
}
</style>
