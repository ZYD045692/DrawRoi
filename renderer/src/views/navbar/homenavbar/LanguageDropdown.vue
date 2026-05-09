<template>
  <div ref="triggerRef" class="home-language-dropdown-wrapper" @mouseenter="showMenu" @mouseleave="hideMenu">

    <!-- 复用 HomeNavbarButton 组件作为触发器 -->
    <HomeNavbarButton :is-active="isOpen">
      <div class="home-trigger-content">
        <span>{{ currentLanguageName }}</span>
        <span class="home-arrow-wrap" :class="{ 'is-rotated': isOpen }">
          <svg width="10" height="10" viewBox="0 0 12 12" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path
              d="M11.4985 4.82911L8.47547 7.85218C7.10971 9.21793 4.88731 9.21793 3.52156 7.85218L0.49849 4.82911L1.87496 3.45264L4.93748 6.51734C5.52335 7.10363 6.47368 7.10363 7.05955 6.51734L10.1221 3.45265L11.4985 4.82911Z"
              fill="currentColor"></path>
          </svg>
        </span>
      </div>
    </HomeNavbarButton>

    <!-- 传送门：下拉菜单，确保层级正确且不被裁剪 -->
    <teleport to="body">
      <transition name="home-header-sub-menu">
        <div v-if="isOpen" class="home-header__sub-menu-container home-teleported" :style="menuStyle"
          @mouseenter="showMenu" @mouseleave="hideMenu">
          <ul class="home-header__sub-menu">
            <li v-for="(lang, index) in availableLanguages" :key="lang.value" class="home-header__sub-menu-item"
              :style="{ '--i': index }" @click="selectLanguage(lang.value)">
              <a href="javascript:void(0)" class="home-header__sub-menu-link">
                <div class="home-header__wrap">
                  <p class="home-header__sub-menu-label">{{ lang.label }}</p>
                  <!-- 交互箭头动效 -->
                  <svg class="home-header__sub-menu-arrow" width="13.6" height="14" viewBox="0 0 17 18" fill="none"
                    xmlns="http://www.w3.org/2000/svg">
                    <path
                      d="M8.3253 2.37092L13.39 7.4356L0.182315 7.4356L0.183098 10.565L13.3908 10.565L8.32609 15.6297L10.5392 17.8428L15.1394 13.2426C17.4825 10.8994 17.4825 7.10043 15.1394 4.75729L10.5391 0.15707L8.3253 2.37092Z"
                      fill="currentColor"></path>
                  </svg>
                </div>
              </a>
            </li>
          </ul>
        </div>
      </transition>
    </teleport>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue';
import { useI18n } from 'vue-i18n';
import HomeNavbarButton from '@/components/HomeNavbarButton.vue';
import { consoleLogger } from '@/utils/console';

const { locale, t, messages } = useI18n();

const isOpen = ref(false);
const triggerRef = ref<HTMLElement | null>(null);
const menuPosition = ref({ top: 0, left: 0 });

const menuStyle = computed(() => ({
  top: `${menuPosition.value.top}px`,
  left: `${menuPosition.value.left}px`,
}));

// 动态计算菜单显示位置
const updatePosition = () => {
  if (triggerRef.value) {
    const rect = triggerRef.value.getBoundingClientRect();
    menuPosition.value = {
      top: rect.bottom,
      left: rect.left + rect.width / 2,
    };
  }
};

const showMenu = () => {
  updatePosition();
  isOpen.value = true;
};

const hideMenu = () => {
  isOpen.value = false;
};

// 计算可用语言列表
const availableLanguages = computed(() => {
  const languageCodes = Object.getOwnPropertyNames(messages.value);
  return languageCodes.map(code => ({
    value: code,
    label: t(`languages.${code}`)
  }));
});

// 当前语言显示名称
const currentLanguageName = computed(() => {
  return t(`languages.${locale.value}`);
});

const selectLanguage = (code: string) => {
  locale.value = code;
  consoleLogger.info('Lang', '切换语言:', code);
  isOpen.value = false;
};

onMounted(() => {
  window.addEventListener('resize', updatePosition);
  window.addEventListener('scroll', updatePosition, true);
});

onUnmounted(() => {
  window.removeEventListener('resize', updatePosition);
  window.removeEventListener('scroll', updatePosition, true);
});
</script>

<style scoped>
.home-language-dropdown-wrapper {
  position: relative;
  display: inline-block;
}

.home-trigger-content {
  display: flex;
  align-items: center;
  gap: 8px;
}

.home-arrow-wrap {
  display: flex;
  align-items: center;
  transition: transform 0.6s cubic-bezier(0.19, 1, 0.22, 1);
}

.home-arrow-wrap.is-rotated {
  transform: rotate(180deg);
}
</style>

<style>
/* 全局样式：挂载在 body 上的 Teleported 菜单 */
.home-header__sub-menu-container.home-teleported {
  position: fixed;
  transform: translateX(-25%);
  padding-top: 20px;
  z-index: 666;
  transform-origin: top center;
}

.home-header__sub-menu {
  background-color: #ffffff;
  border-radius: 16px;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.15);
  padding: 8px;
  min-width: 160px;
  list-style: none;
  margin: 0;
  overflow: hidden;
}

.home-header__sub-menu-item {
  margin-bottom: 2px;
  opacity: 0;
  animation: home-header-item-in 0.8s cubic-bezier(0.19, 1, 0.22, 1) forwards;
  animation-delay: calc(var(--i) * 0.08s);
}

.home-header__sub-menu-item:last-child {
  margin-bottom: 0;
}

.home-header__sub-menu-link {
  display: block;
  padding: 16px 16px;
  text-decoration: none;
  border-radius: 10px;
  transition: all 0.4s cubic-bezier(0.19, 1, 0.22, 1);
  position: relative;
}

.home-header__sub-menu-link:hover {
  transform: translateX(4px);
}

.home-header__wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.home-header__sub-menu-label {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: var(--navbar-home-font-color);
}

.home-header__sub-menu-arrow {
  color: var(--navbar-home-font-color);
  opacity: 0;
  transform: translateX(-10px);
  transition: var(--animation-3s);
}

.home-header__sub-menu-link:hover .home-header__sub-menu-arrow {
  opacity: 1;
  transform: translateX(0);
}

/* 动效：进场与退场深度还原 */
.home-header-sub-menu-enter-active {
  transition: all 0.8s cubic-bezier(0.19, 1, 0.22, 1);
}

.home-header-sub-menu-leave-active {
  transition: all 0.4s cubic-bezier(0.19, 1, 0.22, 1);
}

.home-header-sub-menu-enter-from {
  opacity: 0;
  transform: translateX(-25%) translateY(-24px) scale(0.92);
}

.home-header-sub-menu-leave-to {
  opacity: 0;
  transform: translateX(-25%) translateY(-10px) scale(0.98);
}

@keyframes home-header-item-in {
  from {
    opacity: 0;
    transform: translateY(12px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
