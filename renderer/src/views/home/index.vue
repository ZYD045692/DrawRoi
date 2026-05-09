<template>
  <MainContainer>
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-bg-glow" />
      <div class="hero-content">
        <div class="hero-badge">遥感影像变化检测平台</div>
        <div class="hero-logo">
          <AppLogo :size="56" custom-class="hero-app-logo" />
        </div>
        <h1 class="hero-title">
          <span class="text-draw">draw</span><span class="text-roi">Roi</span>
        </h1>
        <p class="hero-subtitle">基于 AI 的光学与合成孔径雷达双时相影像协同变化检测</p>
        <div class="hero-actions">
          <router-link to="/edit" class="btn-primary">
            <el-icon><Upload /></el-icon>
            开始检测
          </router-link>
          <router-link to="/batch-edit" class="btn-secondary">
            <el-icon><FolderOpened /></el-icon>
            批量处理
          </router-link>
          <router-link to="/console" class="btn-secondary">
            <el-icon><Connection /></el-icon>
            API 控制台
          </router-link>
        </div>
        <div class="hero-scroll-indicator">
          <span class="scroll-text">探索更多</span>
          <el-icon class="scroll-arrow"><ArrowDown /></el-icon>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section class="features">
      <div class="section-header">
        <h2 class="section-title">核心功能</h2>
        <p class="section-desc">一站式遥感变化检测，从数据输入到结果输出</p>
      </div>
      <div class="features-grid">
        <router-link :to="feat.route" class="feature-card" v-for="feat in features" :key="feat.title">
          <div class="feature-icon-wrapper" :style="{ background: feat.gradient }">
            <el-icon class="feature-icon"><component :is="feat.icon" /></el-icon>
          </div>
          <h3 class="feature-title">{{ feat.title }}</h3>
          <p class="feature-desc">{{ feat.desc }}</p>
          <div class="feature-arrow">
            <el-icon><ArrowRight /></el-icon>
          </div>
        </router-link>
      </div>
    </section>

    <!-- Stats / Workflow Section -->
    <section class="workflow">
      <div class="section-header">
        <h2 class="section-title">工作流程</h2>
        <p class="section-desc">三步完成遥感影像变化检测</p>
      </div>
      <div class="workflow-steps">
        <div class="step" v-for="(step, idx) in steps" :key="idx">
          <div class="step-number">{{ idx + 1 }}</div>
          <div class="step-divider" v-if="idx < steps.length - 1" />
          <div class="step-content">
            <div class="step-icon-wrapper">
              <el-icon class="step-icon"><component :is="step.icon" /></el-icon>
            </div>
            <h3 class="step-title">{{ step.title }}</h3>
            <p class="step-desc">{{ step.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="cta">
      <div class="cta-card">
        <h2 class="cta-title">准备好开始了吗？</h2>
        <p class="cta-desc">上传你的遥感影像，体验 AI 驱动的变化检测</p>
        <router-link to="/edit" class="btn-primary cta-btn">
          <el-icon><Upload /></el-icon>
          立即开始
        </router-link>
      </div>
    </section>
  </MainContainer>
</template>

<script setup lang="ts">
import MainContainer from '@/components/MainContainer.vue'
import AppLogo from '@/components/AppLogo.vue'
import { Upload, FolderOpened, Connection, ArrowRight, ArrowDown, Picture, Files, Cpu, DataAnalysis } from '@element-plus/icons-vue'

const features = [
  {
    icon: Picture,
    title: '单图检测',
    desc: '上传光学与 SAR 双时相影像，快速获取变化检测结果与可视化热力图',
    route: '/edit',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  },
  {
    icon: Files,
    title: '批量处理',
    desc: '支持 ZIP 压缩包批量上传，自动识别文件对，高效处理大规模数据集',
    route: '/batch-edit',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
  },
  {
    icon: Cpu,
    title: '多模型支持',
    desc: '集成 BIT、DSIFN、FC-EF、HAFF、DTCDSCN 等多种主流变化检测模型',
    route: '/console',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
  },
  {
    icon: Connection,
    title: 'API 接口',
    desc: '提供标准 RESTful API，无缝集成到你的遥感影像处理工作流中',
    route: '/console',
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
  },
]

const steps = [
  {
    icon: Upload,
    title: '上传影像',
    desc: '上传同一区域的双时相光学（OPT）和合成孔径雷达（SAR）影像',
  },
  {
    icon: Cpu,
    title: 'AI 推理',
    desc: '选择检测模型，系统自动完成影像配准、变化检测与结果生成',
  },
  {
    icon: DataAnalysis,
    title: '分析结果',
    desc: '查看变化检测掩膜与热力图，下载结果用于后续 GIS 分析',
  },
]
</script>

<style scoped>
/* ========== Hero Section ========== */
.hero {
  position: relative;
  min-height: calc(100vh - var(--navbar-height) - 80px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 60px 20px 80px;
  overflow: hidden;
}

.hero-bg-glow {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 700px;
  height: 700px;
  transform: translate(-50%, -50%);
  background: radial-gradient(circle, rgba(64, 158, 255, 0.08) 0%, transparent 70%);
  pointer-events: none;
}

.hero-content {
  position: relative;
  z-index: 1;
  text-align: center;
  max-width: 680px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  padding: 6px 18px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 2px;
  color: var(--muted-grey);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  margin-bottom: 24px;
}

.hero-logo {
  margin-bottom: 16px;
}

.hero-app-logo {
  color: var(--muted-white);
  opacity: 0.6;
  filter: drop-shadow(0 0 20px rgba(255, 255, 255, 0.1));
}

.hero-title {
  font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 72px;
  font-weight: 700;
  margin: 0 0 20px;
  letter-spacing: 4px;
}

.text-draw {
  color: var(--muted-white);
}

.text-roi {
  color: var(--muted-grey);
}

.hero-subtitle {
  font-size: 18px;
  color: var(--main-content-subtitle-color);
  line-height: 1.7;
  margin: 0 0 40px;
  max-width: 520px;
  opacity: 0.8;
}

.hero-actions {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  justify-content: center;
}

.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 32px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  text-decoration: none;
  color: #000;
  background: linear-gradient(135deg, #f9f9f9, #e6e6e6);
  border: none;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  box-shadow: 0 4px 20px rgba(255, 255, 255, 0.1);
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(255, 255, 255, 0.15);
}

.btn-secondary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 28px;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 500;
  text-decoration: none;
  color: var(--muted-white);
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.12);
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  transform: translateY(-2px);
}

.hero-scroll-indicator {
  position: absolute;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  animation: fadeInUp 1s ease 1s both;
}

.scroll-text {
  font-size: 12px;
  color: var(--muted-grey);
  letter-spacing: 3px;
  text-transform: uppercase;
}

.scroll-arrow {
  color: var(--muted-grey);
  font-size: 18px;
  animation: bounceDown 2s ease-in-out infinite;
}

@keyframes bounceDown {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(6px); }
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ========== Section Common ========== */
.section-header {
  text-align: center;
  margin-bottom: 48px;
}

.section-title {
  font-size: 36px;
  font-weight: 700;
  margin: 0 0 12px;
  background-image: var(--main-content-title-color);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
  letter-spacing: 2px;
}

.section-desc {
  font-size: 17px;
  color: var(--main-content-subtitle-color);
  margin: 0;
  opacity: 0.8;
}

/* ========== Features Section ========== */
.features {
  padding: 80px 20px;
  max-width: 1100px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
}

.feature-card {
  display: flex;
  flex-direction: column;
  padding: 28px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.06);
  transition: all 0.35s cubic-bezier(0.22, 1, 0.36, 1);
  cursor: pointer;
  text-decoration: none;
  position: relative;
  overflow: hidden;
}

.feature-card::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 16px;
  opacity: 0;
  background: radial-gradient(600px circle at var(--mouse-x, 50%) var(--mouse-y, 50%), rgba(255, 255, 255, 0.03), transparent 40%);
  transition: opacity 0.5s;
  pointer-events: none;
}

.feature-card:hover::before {
  opacity: 1;
}

.feature-card:hover {
  transform: translateY(-4px);
  border-color: rgba(255, 255, 255, 0.15);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.feature-icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  border-radius: 12px;
  margin-bottom: 20px;
  flex-shrink: 0;
}

.feature-icon {
  font-size: 22px;
  color: #fff;
}

.feature-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--muted-white);
  margin: 0 0 10px;
}

.feature-desc {
  font-size: 14px;
  color: var(--muted-grey);
  line-height: 1.6;
  margin: 0;
  flex: 1;
}

.feature-arrow {
  margin-top: 16px;
  color: var(--muted-grey);
  font-size: 16px;
  transition: transform 0.3s;
}

.feature-card:hover .feature-arrow {
  transform: translateX(4px);
  color: var(--muted-white);
}

/* ========== Workflow Section ========== */
.workflow {
  padding: 80px 20px 100px;
  max-width: 900px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
}

.workflow-steps {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.step {
  display: flex;
  align-items: flex-start;
  gap: 28px;
  position: relative;
}

.step-number {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  font-size: 16px;
  font-weight: 700;
  color: #000;
  background: linear-gradient(135deg, #f9f9f9, #e6e6e6);
  flex-shrink: 0;
  position: relative;
  z-index: 1;
}

.step-divider {
  position: absolute;
  left: 19.5px;
  top: 40px;
  bottom: -20px;
  width: 1px;
  background: linear-gradient(to bottom, rgba(255, 255, 255, 0.15), transparent);
}

.step-content {
  display: flex;
  flex-direction: column;
  padding-bottom: 48px;
  flex: 1;
}

.step-icon-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.step-icon {
  font-size: 20px;
  color: var(--muted-white);
  opacity: 0.7;
}

.step-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--muted-white);
  margin: 0;
}

.step-desc {
  font-size: 14px;
  color: var(--muted-grey);
  line-height: 1.6;
  margin: 6px 0 0;
}

/* ========== CTA Section ========== */
.cta {
  padding: 40px 20px 100px;
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
}

.cta-card {
  text-align: center;
  padding: 60px 40px;
  border-radius: 24px;
  background: radial-gradient(ellipse at center, rgba(64, 158, 255, 0.06), transparent);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.cta-title {
  font-size: 32px;
  font-weight: 700;
  margin: 0 0 12px;
  background-image: var(--main-content-title-color);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
}

.cta-desc {
  font-size: 16px;
  color: var(--muted-grey);
  margin: 0 0 32px;
  opacity: 0.8;
}

.cta-btn {
  padding: 16px 40px;
  font-size: 17px;
}
</style>
