<template>
  <div class="login-page">
    <!-- 左侧品牌区 -->
    <div class="login-left">
      <div class="left-bg">
        <div class="bg-shape s1"></div>
        <div class="bg-shape s2"></div>
        <div class="bg-shape s3"></div>
        <div class="bg-shape s4"></div>
        <div class="grid-overlay"></div>
      </div>
      <div class="left-content">
        <div class="brand-logo">
          <AppLogo :size="44" custom-class="logo-svg" />
          <span class="logo-text">DrawROI</span>
        </div>
        <div class="brand-hero">
          <h1>管理员控制台</h1>
          <p>高效管理用户、任务与数据标注，<br>驱动智能决策。</p>
        </div>
        <div class="brand-features">
          <div class="feature-item">
            <el-icon :size="18"><DataLine /></el-icon>
            <span>任务进度实时追踪</span>
          </div>
          <div class="feature-item">
            <el-icon :size="18"><UserFilled /></el-icon>
            <span>用户与权限管理</span>
          </div>
          <div class="feature-item">
            <el-icon :size="18"><PictureFilled /></el-icon>
            <span>标注数据可视化审查</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧登录表单区 -->
    <div class="login-right">
      <div class="login-card">
        <div class="login-header">
          <h2>欢迎回来</h2>
          <p>请输入管理员账号登录系统</p>
        </div>

        <el-form :model="form" class="login-form" @submit.prevent="handleLogin">
          <el-form-item>
            <div class="input-label">
              <el-icon :size="14"><Message /></el-icon>
              <span>邮箱地址</span>
            </div>
            <el-input
              v-model="form.email"
              placeholder="admin@drawroi.top"
              size="large"
              class="login-input"
            />
          </el-form-item>

          <el-form-item>
            <div class="input-label">
              <el-icon :size="14"><Lock /></el-icon>
              <span>登录密码</span>
            </div>
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              show-password
              class="login-input"
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              class="login-btn"
              :loading="loading"
              @click="handleLogin"
            >
              <template #loading>
                <el-icon class="is-loading"><Loading /></el-icon>
                <span>登录中...</span>
              </template>
              <span v-if="!loading">安全登录</span>
            </el-button>
          </el-form-item>
        </el-form>

        <div class="login-footer">
          <div class="security-badge">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            <span>SSL 加密传输保护</span>
          </div>
          <p class="copyright">© DrawROI Management System</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Message,
  Lock,
  DataLine,
  UserFilled,
  PictureFilled,
  Loading
} from '@element-plus/icons-vue'
import AppLogo from '@/components/AppLogo.vue'
import { adminLogin } from '@/api/service'
import { useAdminAuthStore } from '@/stores/adminAuth'

async function sha256(plain: string): Promise<string> {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(plain))
  return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, '0')).join('')
}

const router = useRouter()
const adminAuth = useAdminAuthStore()
const loading = ref(false)

const form = reactive({
  email: '',
  password: '',
})

async function handleLogin() {
  if (!form.email || !form.password) {
    ElMessage.warning('请输入邮箱和密码')
    return
  }
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(form.email)) {
    ElMessage.warning('邮箱格式不正确')
    return
  }
  if (form.password.length < 8) {
    ElMessage.warning('密码至少8位')
    return
  }
  loading.value = true
  try {
    const hashedPassword = await sha256(form.password)
    const data = await adminLogin({ email: form.email, password: hashedPassword })
    adminAuth.signin(data)
    ElMessage.success('登录成功')
    router.push('/')
  } catch (err: unknown) {
    ElMessage.error(err instanceof Error ? err.message : '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}

/* ===== 左侧品牌区 ===== */
.login-left {
  position: relative;
  flex: 1.2;
  min-width: 420px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(160deg, #0f172a 0%, #1e1b4b 40%, #312e81 100%);
  overflow: hidden;
}

.left-bg {
  position: absolute;
  inset: 0;
  overflow: hidden;
}

.bg-shape {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
  opacity: 0.35;
  animation: float 8s ease-in-out infinite;
}

.s1 {
  width: 400px;
  height: 400px;
  background: #6366f1;
  top: -100px;
  right: -80px;
  animation-delay: 0s;
}

.s2 {
  width: 300px;
  height: 300px;
  background: #8b5cf6;
  bottom: -60px;
  left: -40px;
  animation-delay: -2s;
}

.s3 {
  width: 200px;
  height: 200px;
  background: #ec4899;
  top: 40%;
  left: 60%;
  opacity: 0.2;
  animation-delay: -4s;
}

.s4 {
  width: 250px;
  height: 250px;
  background: #06b6d4;
  bottom: 20%;
  right: 20%;
  opacity: 0.15;
  animation-delay: -6s;
}

@keyframes float {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-20px) scale(1.05); }
}

.grid-overlay {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
  background-size: 50px 50px;
  mask-image: linear-gradient(to bottom, transparent, black 20%, black 80%, transparent);
  -webkit-mask-image: linear-gradient(to bottom, transparent, black 20%, black 80%, transparent);
}

.left-content {
  position: relative;
  z-index: 1;
  max-width: 420px;
  padding: 40px;
  color: #fff;
}

.brand-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 60px;
}

.logo-svg {
  width: 44px;
  height: 40px;
  color: #fff;
  filter: drop-shadow(0 2px 8px rgba(99, 102, 241, 0.4));
}

.logo-text {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.5px;
}

.brand-hero {
  margin-bottom: 48px;
}

.brand-hero h1 {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 16px;
  line-height: 1.2;
  background: linear-gradient(to right, #fff, #c7d2fe);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.brand-hero p {
  font-size: 16px;
  line-height: 1.7;
  color: rgba(255, 255, 255, 0.6);
}

.brand-features {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.55);
  transition: color 0.3s;
}

.feature-item:hover {
  color: rgba(255, 255, 255, 0.85);
}

.feature-item .el-icon {
  color: #818cf8;
}

/* ===== 右侧登录区 ===== */
.login-right {
  flex: 1;
  min-width: 420px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8fafc;
  position: relative;
}

.login-card {
  width: 100%;
  max-width: 400px;
  padding: 0 40px;
}

.login-header {
  margin-bottom: 32px;
}

.login-header h2 {
  font-size: 26px;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 8px;
}

.login-header p {
  font-size: 14px;
  color: #64748b;
}

.login-form :deep(.el-form-item) {
  margin-bottom: 20px;
}

.input-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  color: #334155;
  margin-bottom: 6px;
}

.input-label .el-icon {
  color: #6366f1;
}

.login-input :deep(.el-input__wrapper) {
  border-radius: 10px;
  padding: 4px 16px;
  height: 46px;
  background: #fff;
  box-shadow: 0 0 0 1px #e2e8f0 inset;
  transition: all 0.2s;
}

.login-input :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #6366f1 inset;
}

.login-input :deep(.el-input__inner::placeholder) {
  color: #94a3b8;
}

/* 覆盖浏览器自动填充的蓝色背景 */
.login-input :deep(.el-input__inner:-webkit-autofill),
.login-input :deep(.el-input__inner:-webkit-autofill:hover),
.login-input :deep(.el-input__inner:-webkit-autofill:focus) {
  -webkit-box-shadow: 0 0 0 1000px #fff inset !important;
  -webkit-text-fill-color: #0f172a !important;
  transition: background-color 5000s ease-in-out 0s;
}

.login-btn {
  width: 100%;
  height: 46px;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  border: none;
  transition: all 0.25s;
}

.login-btn:hover {
  transform: translateY(-1px);
  opacity: 0.95;
}

.login-btn:active {
  transform: translateY(0);
}

.login-footer {
  margin-top: 40px;
  text-align: center;
}

.security-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #94a3b8;
  padding: 6px 14px;
  background: #f1f5f9;
  border-radius: 20px;
  margin-bottom: 16px;
}

.security-badge .el-icon {
  color: #10b981;
}

.copyright {
  font-size: 12px;
  color: #cbd5e1;
}

/* ===== 响应式 ===== */
@media (max-width: 900px) {
  .login-left {
    display: none;
  }
  .login-right {
    min-width: auto;
    width: 100%;
  }
}
</style>
