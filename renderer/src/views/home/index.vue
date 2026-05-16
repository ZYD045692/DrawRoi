<template>
  <div class="home">
    <!-- Hero -->
    <section class="hero" :style="{ backgroundImage: `linear-gradient(to bottom, rgba(0,0,0,0.35), rgba(0,0,0,0.6)), url(${bgImage})` }">
      <div class="hero-content">
        <h1 class="hero-title">{{ t('homePage.heroTitle') }}</h1>
        <p class="hero-desc">{{ t('homePage.heroDesc') }}</p>
        <router-link to="/detect" class="hero-cta">{{ t('homePage.startBtn') }}</router-link>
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
        :key="item.tag"
        :class="{ reverse: idx % 2 === 1 }"
      >
        <div class="showcase-image">
          <img :src="item.image" :alt="item.title" loading="lazy" />
        </div>
        <div class="showcase-text">
          <div class="showcase-text-inner">
            <span class="showcase-tag">{{ item.tag }}</span>
            <h2 class="showcase-title">{{ item.title }}</h2>
            <p class="showcase-desc">{{ item.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Demo Result -->
    <section class="demo">
      <div class="demo-header">
        <h2>{{ t('homePage.demo.title') }}</h2>
      </div>
      <div class="demo-grid">
        <div class="demo-card">
          <div class="demo-image"><img :src="optImg" alt="OPT" /></div>
          <span class="demo-label">{{ t('homePage.demo.opt') }}</span>
        </div>
        <div class="demo-card">
          <div class="demo-image"><img :src="sarImg" alt="SAR" /></div>
          <span class="demo-label">{{ t('homePage.demo.sar') }}</span>
        </div>
        <div class="demo-card">
          <div class="demo-image"><img :src="resImg" alt="Result" /></div>
          <span class="demo-label">{{ t('homePage.demo.result') }}</span>
        </div>
        <div class="demo-card">
          <div class="demo-image"><img :src="heatmapImg" alt="Heatmap" /></div>
          <span class="demo-label">{{ t('homePage.demo.heatmap') }}</span>
        </div>
      </div>
    </section>

    <!-- Workflow -->
    <section class="workflow">
      <div class="workflow-header">
        <h2>{{ t('homePage.workflowTitle') }}</h2>
      </div>
      <div class="workflow-steps">
        <div class="step" v-for="(step, idx) in steps" :key="idx">
          <div class="step-content">
            <span class="step-num">0{{ idx + 1 }}</span>
            <h3>{{ step.title }}</h3>
            <p>{{ step.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta">
      <h2>{{ t('homePage.ctaTitle') }}</h2>
      <router-link to="/detect" class="btn-primary">{{ t('homePage.startBtn') }}</router-link>
    </section>

    <!-- Footer -->
    <footer class="footer">
      <span class="footer-brand">drawRoi</span>
      <span class="footer-desc">{{ t('homePage.footerDesc') }}</span>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import bgImage from '@/assets/background.avif'
import showcase1 from '@/assets/showcase-image1.avif'
import showcase2 from '@/assets/showcase-image2.avif'
import showcase3 from '@/assets/showcase-image3.avif'
import optImg from '@/assets/opt.webp'
import sarImg from '@/assets/sar.webp'
import resImg from '@/assets/res.webp'
import heatmapImg from '@/assets/heatmap.webp'

const { t } = useI18n()

const stats = computed(() => [
  { value: '4+', label: t('homePage.stats.models') },
  { value: '<3s', label: t('homePage.stats.latency') },
  { value: '256²', label: t('homePage.stats.resolution') },
  { value: 'REST', label: t('homePage.stats.api') },
])

const showcases = computed(() => [
  {
    tag: t('homePage.showcase.optical.tag'),
    title: t('homePage.showcase.optical.title'),
    desc: t('homePage.showcase.optical.desc'),
    image: showcase1,
  },
  {
    tag: t('homePage.showcase.sar.tag'),
    title: t('homePage.showcase.sar.title'),
    desc: t('homePage.showcase.sar.desc'),
    image: showcase2,
  },
  {
    tag: t('homePage.showcase.ai.tag'),
    title: t('homePage.showcase.ai.title'),
    desc: t('homePage.showcase.ai.desc'),
    image: showcase3,
  },
])

const steps = computed(() => [
  { title: t('homePage.steps.upload.title'), desc: t('homePage.steps.upload.desc') },
  { title: t('homePage.steps.detect.title'), desc: t('homePage.steps.detect.desc') },
  { title: t('homePage.steps.result.title'), desc: t('homePage.steps.result.desc') },
])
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
  height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background-image:
    linear-gradient(to bottom, rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.6));
  background-size: cover;
  background-position: center;
}

.hero-content {
  margin-top: 100px;
  text-align: center;
  width: 100vw;
  gap: 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.hero-title {
  font-family: 'Mona Sans', sans-serif;
  font-size: 72px;
  font-weight: 500;
  line-height: 1.05;
  letter-spacing: -0.03em;
  color: #fff;
  margin: 0;
}

.hero-desc {
  font-size: 20px;
  font-weight: 400;
  line-height: 1.5;
  color: rgba(255, 255, 255, 0.8);
  margin: 0 0;
}

.hero-cta {
  display: inline-block;
  padding: 14px 36px;
  border-radius: 100px;
  font-size: 15px;
  font-weight: 500;
  text-decoration: none;
  color: #fff;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.4);
  transition: var(--animation-3s);
}

.hero-cta:hover {
  color: #000000;
  background: var(--muted-white);
  transform: scale(1.1);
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
  padding-bottom: 64px;
  width: 80vw;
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
  display: flex;
  justify-content: center;
  align-items: center;
}

.showcase-text-inner {
  max-width: 440px;
  text-align: left;
}

.showcase-tag {
  display: inline-block;
  font-size: 15px;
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
   Demo Result
   ==================== */
.demo {
  padding: 48px 0;
  background: #f6f6f6;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 60px;
}

.demo-header h2 {
  font-size: 40px;
  font-weight: 500;
  letter-spacing: -0.02em;
  color: #111;
  margin: 0;
  text-align: center;
}

.demo-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  width: 80%;
}

.demo-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.demo-image {
  aspect-ratio: 1;
  border-radius: 8px;
  overflow: hidden;
  background: #e0e0e0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.demo-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.demo-card:hover .demo-image img {
  transform: scale(1.05);
}

.demo-label {
  font-size: 14px;
  font-weight: 500;
  color: #555;
  text-align: center;
  letter-spacing: 0.5px;
}

/* ====================
   Workflow
   ==================== */
.workflow {
  padding: 64px 0 128px;
  background: #f6f6f6;
  display: flex;
  justify-content: center;
  flex-direction: column;
  gap:40px;
}

.workflow-header {
  text-align: center;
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
  width: 80vw;
  margin: 0 auto;
}

.step {
  flex: 1;
}

.step-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.step-num {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #aaa;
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
  font-size: 18px;
  color: #000000;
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

  .demo {
    padding: 80px 24px 100px;
  }

  .demo-grid {
    grid-template-columns: repeat(4, 1fr);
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
    grid-template-columns: repeat(4, 1fr);
    gap: 32px;
    padding: 60px 24px;
  }

  .stat-num {
    font-size: 40px;
  }

  .demo-grid {
    grid-template-columns: 1fr;
  }
}
</style>
