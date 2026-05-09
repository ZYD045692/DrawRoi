<template>
  <div class="home">
    <!-- Hero -->
    <section class="hero">
      <div class="hero-content">
        <h1 class="hero-title">发现每一寸<br />地表变化</h1>
        <p class="hero-desc">基于深度学习的双时相遥感影像变化检测</p>
        <router-link to="/edit" class="hero-cta">开始使用</router-link>
      </div>
      <div class="hero-scroll">
        <span>向下滚动</span>
      </div>
    </section>

    <!-- Stats -->
    <section class="stats">
      <div class="stat" v-for="s in stats" :key="s.label">
        <div class="stat-num">{{ s.value }}</div>
        <div class="stat-label">{{ s.label }}</div>
      </div>
    </section>

    <!-- Showcase -->
    <section class="showcase">
      <div
        class="showcase-item"
        v-for="(item, idx) in showcases"
        :key="item.title"
        :class="{ reverse: idx % 2 === 1 }"
      >
        <div class="showcase-image">
          <img :src="item.image" :alt="item.title" loading="lazy" />
        </div>
        <div class="showcase-text">
          <span class="showcase-tag">{{ item.tag }}</span>
          <h2 class="showcase-title">{{ item.title }}</h2>
          <p class="showcase-desc">{{ item.desc }}</p>
        </div>
      </div>
    </section>

    <!-- Workflow -->
    <section class="workflow">
      <div class="workflow-header">
        <h2>三步完成检测</h2>
      </div>
      <div class="workflow-steps">
        <div class="step" v-for="(step, idx) in steps" :key="idx">
          <span class="step-num">0{{ idx + 1 }}</span>
          <h3>{{ step.title }}</h3>
          <p>{{ step.desc }}</p>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta">
      <h2>准备好开始了吗？</h2>
      <router-link to="/edit" class="btn-primary">开始使用</router-link>
    </section>

    <!-- Footer -->
    <footer class="footer">
      <span class="footer-brand">drawRoi</span>
      <span class="footer-desc">跨模态遥感影像变化检测平台</span>
    </footer>
  </div>
</template>

<script setup lang="ts">
const stats = [
  { value: '5+', label: '检测模型' },
  { value: '<30s', label: '单图检测耗时' },
  { value: '256²', label: '标准处理分辨率' },
  { value: 'REST', label: '标准 API 接口' },
]

const showcases = [
  {
    tag: '光学影像',
    title: '灾前地表记录',
    desc: '上传灾前获取的光学遥感影像，清晰记录地表原始状态。支持多波段、多分辨率影像输入。',
    image: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?q=80&w=1600&auto=format&fit=crop',
  },
  {
    tag: 'SAR 雷达',
    title: '全天候灾后监测',
    desc: '合成孔径雷达不受云雨天气影响，穿透云雾，灾后第一时间获取高分辨率地表影像。',
    image: 'https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?q=80&w=1600&auto=format&fit=crop',
  },
  {
    tag: 'AI 分析',
    title: '智能变化检测',
    desc: '基于深度学习的双时相比对分析，自动生成二值变化掩码图与概率热力图，精准定位变化区域。',
    image: 'https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?q=80&w=1600&auto=format&fit=crop',
  },
]

const steps = [
  { title: '上传影像', desc: '上传同一区域的双时相光学和 SAR 影像' },
  { title: 'AI 推理', desc: '选择检测模型，系统自动完成变化检测' },
  { title: '查看结果', desc: '获取掩膜图与热力图，下载用于后续分析' },
]
</script>

<style scoped>
.home {
  position: absolute;
  inset: 0;
  overflow-y: auto;
  overflow-x: hidden;
  -ms-overflow-style: none;
  scrollbar-width: none;
  background: #fff;
  color: #111;
}

.home::-webkit-scrollbar {
  display: none;
}

/* ====================
   Hero
   ==================== */
.hero {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: calc(var(--navbar-height, 90px) + 40px) 24px 80px;
  background-image:
    linear-gradient(to bottom, rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.6)),
    url('https://images.unsplash.com/photo-1451187580459-43490279c0fa?q=80&w=2832&auto=format&fit=crop');
  background-size: cover;
  background-position: center;
}

.hero-content {
  text-align: center;
  max-width: 720px;
}

.hero-title {
  font-size: 72px;
  font-weight: 500;
  line-height: 1.05;
  letter-spacing: -0.03em;
  color: #fff;
  margin: 0 0 20px;
}

.hero-desc {
  font-size: 20px;
  font-weight: 400;
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.8);
  margin: 0 0 36px;
}

.hero-cta {
  display: inline-block;
  padding: 14px 36px;
  border-radius: 100px;
  font-size: 15px;
  font-weight: 500;
  text-decoration: none;
  color: #111;
  background: #fff;
  transition: all 0.25s ease;
}

.hero-cta:hover {
  background: rgba(255, 255, 255, 0.9);
  transform: translateY(-2px);
}

.hero-scroll {
  position: absolute;
  bottom: 40px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 13px;
  color: rgba(255, 255, 255, 0.5);
  letter-spacing: 1px;
}

/* ====================
   Stats
   ==================== */
.stats {
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 100px 24px;
  max-width: 1200px;
  margin: 0 auto;
  gap: 48px;
}

.stat {
  text-align: center;
}

.stat-num {
  font-size: 52px;
  font-weight: 500;
  color: #111;
  letter-spacing: -0.03em;
  line-height: 1;
  margin-bottom: 10px;
  font-variant-numeric: tabular-nums;
}

.stat-label {
  font-size: 14px;
  color: #888;
  letter-spacing: 0.5px;
}

/* ====================
   Showcase
   ==================== */
.showcase {
  padding: 0 48px 160px;
  max-width: 1400px;
  margin: 0 auto;
}

.showcase-item {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 100px;
  align-items: center;
  margin-bottom: 160px;
}

.showcase-item:last-child {
  margin-bottom: 0;
}

.showcase-item.reverse {
  direction: rtl;
}

.showcase-item.reverse > * {
  direction: ltr;
}

.showcase-image {
  position: relative;
  aspect-ratio: 4 / 3;
  border-radius: 4px;
  overflow: hidden;
  background: #f0f0f0;
}

.showcase-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.8s cubic-bezier(0.22, 1, 0.36, 1);
}

.showcase-item:hover .showcase-image img {
  transform: scale(1.04);
}

.showcase-text {
  padding: 20px 0;
  max-width: 440px;
}

.showcase-tag {
  display: inline-block;
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: #999;
  margin-bottom: 20px;
}

.showcase-title {
  font-size: 42px;
  font-weight: 500;
  line-height: 1.2;
  letter-spacing: -0.02em;
  color: #111;
  margin: 0 0 20px;
}

.showcase-desc {
  font-size: 17px;
  line-height: 1.7;
  color: #666;
  margin: 0;
}

/* ====================
   Workflow
   ==================== */
.workflow {
  padding: 140px 48px;
  background: #f6f6f6;
}

.workflow-header {
  text-align: center;
  margin-bottom: 80px;
}

.workflow-header h2 {
  font-size: 40px;
  font-weight: 500;
  letter-spacing: -0.02em;
  color: #111;
  margin: 0;
}

.workflow-steps {
  display: flex;
  gap: 80px;
  max-width: 1000px;
  margin: 0 auto;
}

.step {
  flex: 1;
}

.step-num {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #aaa;
  margin-bottom: 20px;
  letter-spacing: 2px;
}

.step h3 {
  font-size: 24px;
  font-weight: 500;
  color: #111;
  margin: 0 0 12px;
  letter-spacing: -0.01em;
}

.step p {
  font-size: 16px;
  line-height: 1.6;
  color: #666;
  margin: 0;
}

/* ====================
   CTA
   ==================== */
.cta {
  padding: 160px 24px;
  text-align: center;
  background: #0a0a0a;
}

.cta h2 {
  font-size: 44px;
  font-weight: 500;
  color: #fff;
  letter-spacing: -0.02em;
  margin: 0 0 32px;
}

.btn-primary {
  display: inline-block;
  padding: 16px 40px;
  border-radius: 100px;
  font-size: 15px;
  font-weight: 500;
  text-decoration: none;
  color: #111;
  background: #fff;
  transition: all 0.25s ease;
}

.btn-primary:hover {
  background: rgba(255, 255, 255, 0.85);
  transform: translateY(-2px);
}

/* ====================
   Footer
   ==================== */
.footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 40px 48px;
  max-width: 1400px;
  margin: 0 auto;
}

.footer-brand {
  font-size: 18px;
  font-weight: 600;
  color: #111;
  letter-spacing: -0.01em;
}

.footer-desc {
  font-size: 14px;
  color: #999;
}

/* ====================
   Responsive
   ==================== */
@media (max-width: 900px) {
  .hero-title {
    font-size: 52px;
  }

  .showcase {
    padding: 0 24px 100px;
  }

  .showcase-item {
    grid-template-columns: 1fr;
    gap: 40px;
    margin-bottom: 100px;
  }

  .showcase-item.reverse {
    direction: ltr;
  }

  .showcase-title {
    font-size: 32px;
  }

  .workflow {
    padding: 100px 24px;
  }

  .workflow-steps {
    flex-direction: column;
    gap: 48px;
  }

  .cta h2 {
    font-size: 32px;
  }

  .footer {
    flex-direction: column;
    gap: 8px;
    text-align: center;
    padding: 32px 24px;
  }
}

@media (max-width: 480px) {
  .hero-title {
    font-size: 40px;
  }

  .stats {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 32px;
    padding: 60px 24px;
  }

  .stat-num {
    font-size: 40px;
  }
}
</style>
