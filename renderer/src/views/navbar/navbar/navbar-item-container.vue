<template>
  <div class="navbar-item-container">
    <div v-for="(item, index) of navbarItems" :key="index" :id="`navbar-${item.ident}`">
      <navbarButton :is-active="isActive(item.ident)" @click="gotoOption(item.ident)">
        {{ t(item.ident) }}
      </navbarButton>
    </div>
    <!-- 语言切换按钮 -->
    <LanguageDropdown />
  </div>
</template>

<script setup lang="ts">
import { useI18n } from 'vue-i18n';
import { useRoute, useRouter } from 'vue-router';
import { navbarItems } from '../navbar';
import LanguageDropdown from './LanguageDropdown.vue'
import navbarButton from '@/components/NavbarButton.vue'

const route = useRoute();
const router = useRouter();
const { t } = useI18n(); // 解构出翻译函数 t

// 判断当前菜单项是否激活
function isActive(name: string) {
  return route.name === name;
}

const baseUrl = import.meta.env.BASE_URL;

// 跳转路由
function gotoOption(ident: string) {
  router.push(`${baseUrl}${ident}`);
}
</script>

<style scoped>
.navbar-item-container {
  width: auto;
  display: flex;
  flex-direction: row;
  position: relative;
  gap: 0px;
}
</style>
