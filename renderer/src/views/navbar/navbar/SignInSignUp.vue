<template>
  <div class="sign-overlay">
    <div class="sign-container">
      <!-- 表单容器 -->
      <div class="form-container" :class="{ 'moved': !isSwapped }" :style="{ opacity: formOpacity }">
        <div class="auth-form-container">
          <div class="auth-header">
            <img :src="currentIcon" alt="auth-icon" />
            <h1>{{ currentTitle }}</h1>
          </div>
          <form class="auth-form">
            <AuthInput v-for="(value, key) in currentForm" :key="key" :label="t(`auth.${key}`)"
              :placeholder="t(`auth.${currentForm[key]}`)" v-model="formData[key]"
              :type="['password', 'confirmPassword'].includes(key) ? 'password' : 'text'" />
          </form>
          <AuthButton :icon="currentIcon" :text="currentButtonText" @click="handleSubmit" />
        </div>
      </div>
      <!-- 侧边栏容器 -->
      <div class="sidebar-container" :class="{ 'moved': !isSwapped }" :style="{ opacity: sidebarOpacity }">
        <div class="sidebar-button-container">
          <AuthButton :icon="sidebarIcon" :text="sidebarButtonText" @click="swappage" />
          <CloseButton :text="t('auth.button.return')" @click="closeAuthVisible" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, reactive } from 'vue'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '@/stores/auth'
import AuthButton from '@/components/AuthButton.vue'
import CloseButton from '@/components/CloseButton.vue'
import AuthInput from '@/components/AuthInput.vue'
import { authForm } from '@/views/navbar/auth'
import { login, register } from '@/api/service'
import { useMessage } from '@/utils/message'
import { consoleLogger } from '@/utils/console'

async function sha256(plain: string): Promise<string> {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(plain))
  return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, '0')).join('')
}

const msg = useMessage()
const { t } = useI18n()
const authStore = useAuthStore()

// 滑动状态
const isSwapped = ref(true)        // 控制容器位置
const textState = ref(true)         // 控制文字内容
const isTransitioning = ref(false)
const sidebarOpacity = ref(0.8)        // 控制侧边栏透明度
const formOpacity = ref(0.8)           // 控制表单容器透明度

// 表单数据
const formData = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  avatarLink: ''
})

// 处理图片路径
const signinSvg = new URL('@/assets/signin.svg', import.meta.url).href
const signupSvg = new URL('@/assets/signup.svg', import.meta.url).href

// 当前表单配置 - 基于textState而不是isSwapped
const currentForm = computed(() => {
  return textState.value ? authForm['sign-in'] : authForm['sign-up']
})

// 当前显示的图标 - 基于textState
const currentIcon = computed(() => {
  return textState.value ? signinSvg : signupSvg
})

// 当前显示的标题
const currentTitle = computed(() => {
  return t(textState.value ? 'auth.sign-in' : 'auth.sign-up')
})

// 当前按钮文字
const currentButtonText = computed(() => {
  return t(textState.value ? 'auth.button.sign-in' : 'auth.button.sign-up')
})

// 侧边栏图标
const sidebarIcon = computed(() => {
  return !textState.value ? signinSvg : signupSvg
})

// 侧边栏按钮文字
const sidebarButtonText = computed(() => {
  return t(!textState.value ? 'auth.button.sign-in' : 'auth.button.sign-up')
})

function closeAuthVisible() {
  authStore.closeAuthVisible()
}

async function handleSubmit() {
  // 邮箱格式校验
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

  // 根据当前视图执行登录或注册
  if (textState.value) {
    // 登录
    if (!formData.email || !formData.password) {
      msg.warning('请填写邮箱和密码')
      return
    }
    if (!emailRegex.test(formData.email)) {
      msg.warning('邮箱格式不正确')
      return
    }
    try {
      const hashedPassword = await sha256(formData.password)
      const user = await login({ email: formData.email, password: hashedPassword })
      authStore.signin(user)
      authStore.closeAuthVisible()
      consoleLogger.info('Auth', '登录成功')
      msg.success('登录成功')
    } catch (error) {
      msg.error(error instanceof Error ? error.message : '登录失败')
    }
  } else {
    // 注册
    if (!formData.username || !formData.email || !formData.password) {
      msg.warning('请填写用户名、邮箱和密码')
      return
    }
    if (!emailRegex.test(formData.email)) {
      msg.warning('邮箱格式不正确')
      return
    }
    if (formData.password.length < 8) {
      msg.warning('密码至少8位')
      return
    }
    if (formData.password !== formData.confirmPassword) {
      msg.warning('两次输入的密码不一致')
      return
    }
    try {
      const hashedPassword = await sha256(formData.password)
      const user = await register({ name: formData.username, email: formData.email, password: hashedPassword })
      authStore.signin(user)
      authStore.closeAuthVisible()
      consoleLogger.info('Auth', '注册成功')
      msg.success('注册成功')
    } catch (error) {
      msg.error(error instanceof Error ? error.message : '注册失败')
    }
  }
}

function swappage() {
  if (isTransitioning.value) return

  isTransitioning.value = true

  // 开始移动时设置透明度
  sidebarOpacity.value = 0.3
  formOpacity.value = 0.8

  // 立即切换容器位置
  isSwapped.value = !isSwapped.value

  // 60%时恢复透明度 (1.5 * 1000 * 0.6 = 900ms)
  setTimeout(() => {
    sidebarOpacity.value = 1
    formOpacity.value = 0.8
  }, 1.5 * 1000 * 0.3)

  // 80%时切换文字和结束过渡状态 (1.5 * 1000 * 0.8 = 1200ms)
  setTimeout(() => {
    textState.value = !textState.value
    isTransitioning.value = false
  }, 1.5 * 1000 * 0.6)
}
</script>

<style scoped>
.sign-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.sign-container {
  position: absolute;
  background-color: rgb(247, 96, 96);
  border-radius: 20px;
  width: 1000px;
  height: 600px;
  z-index: 10000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.form-container {
  min-width: 600px;
  min-height: 100%;
  border-radius: 20px 0 0 20px;
  margin: 0;
  padding: 0;
  background-color: rgb(70, 71, 101, 0.8);
  transition: var(--move-animation), opacity 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10002;
}

.sidebar-container {
  min-width: 400px;
  min-height: 100%;
  border-radius: 0 20px 20px 0;
  margin: 0;
  padding: 0;
  background-color: rgb(60, 113, 114, 0.8);
  transition: var(--move-animation), opacity 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  gap: 20px;
  z-index: 10001;
}

.sidebar-button-container {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 20px;
}

.form-container.moved {
  transform: translateX(400px);
  border-radius: 0 20px 20px 0;
}

.sidebar-container.moved {
  transform: translateX(-600px);
  border-radius: 20px 0 0 20px;
}

.auth-form-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  width: 100%;
  max-width: 400px;
}

/* 统一的图片和标题样式 */
.auth-header {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 20px;
  margin-bottom: 30px;
}

.auth-header img {
  width: 30px;
  height: 30px;
  object-fit: contain;
}

.auth-header h1 {
  color: white;
  font-size: 34px;
  font-weight: 700;
  margin: 0;
  text-align: center;
}

/* 表单样式 */
.auth-form {
  width: 100%;
  margin-bottom: 30px;
}
</style>
