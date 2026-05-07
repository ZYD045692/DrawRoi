<template>
  <div ref="container" class="starfield-wrapper">
    <!-- 背景层：只负责星空渲染 -->
    <div class="starfield-bg" aria-hidden="true">
      <canvas ref="canvasRef" class="starfield-canvas"></canvas>
    </div>
    <!-- 内容层：渲染嵌套内容 -->
    <div class="starfield-content">
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from 'vue';

interface Props {
  quantity?: number;
  staticity?: number;
  ease?: number;
  size?: number;
  color?: string;
  vx?: number;
  vy?: number;
}

const props = withDefaults(defineProps<Props>(), {
  quantity: 100,    // 星星的数量
  staticity: 50,   // 磁吸感应的阻尼系数（越小越灵敏）
  ease: 30,        // 动画平滑度（过渡动画的缓动系数）
  size: 0.3,       // 星星的基础尺寸
  color: '#ffffff', // 星星的颜色
  vx: 0,           // 基础水平移动速度
  vy: 0,           // 基础垂直移动速度
});

const container = ref<HTMLElement | null>(null);
const canvasRef = ref<HTMLCanvasElement | null>(null);
let ctx: CanvasRenderingContext2D | null = null;

interface Star {
  x: number;
  y: number;
  translateX: number;
  translateY: number;
  size: number;
  alpha: number;
  targetAlpha: number;
  dx: number;
  dy: number;
  magnetism: number;
}

let stars: Star[] = [];
const target = { x: 0, y: 0 };
const dpr = typeof window !== 'undefined' ? window.devicePixelRatio || 1 : 1;
let animationFrameId: number | null = null;
let rgbColor = '255, 255, 255';

const hexToRgb = (hex: string) => {
  hex = hex.replace('#', '');
  if (hex.length === 3) hex = hex.split('').map((s) => s + s).join('');
  const bigint = parseInt(hex, 16);
  return [(bigint >> 16) & 255, (bigint >> 8) & 255, bigint & 255];
};

const createStar = (width: number, height: number): Star => {
  return {
    x: Math.random() * width,
    y: Math.random() * height,
    translateX: 0,
    translateY: 0,
    size: Math.random() * 2 + props.size,
    alpha: 0,
    targetAlpha: parseFloat((Math.random() * 0.6 + 0.1).toFixed(1)),
    dx: (Math.random() - 0.5) * 0.1,
    dy: (Math.random() - 0.5) * 0.1,
    magnetism: 0.1 + Math.random() * 4,
  };
};

const mapScale = (val: number, inMin: number, inMax: number, outMin: number, outMax: number) => {
  const result = ((val - inMin) * (outMax - outMin)) / (inMax - inMin) + outMin;
  return result > 0 ? result : 0;
};

const updateSize = () => {
  if (!container.value || !canvasRef.value) return;
  // 始终使用视口大小以适配 fixed 背景
  const width = window.innerWidth;
  const height = window.innerHeight;

  canvasRef.value.width = width * dpr;
  canvasRef.value.height = height * dpr;
  canvasRef.value.style.width = `${width}px`;
  canvasRef.value.style.height = `${height}px`;

  ctx = canvasRef.value.getContext('2d');
  if (ctx) ctx.scale(dpr, dpr);

  stars = Array.from({ length: props.quantity }, () => createStar(width, height));
};

const updateMouseParallax = (e: MouseEvent) => {
  // 基于视口中心计算偏移，适配 fixed 背景
  const width = window.innerWidth;
  const height = window.innerHeight;
  const centerX = width / 2;
  const centerY = height / 2;

  const offsetX = e.clientX - centerX;
  const offsetY = e.clientY - centerY;

  target.x = offsetX;
  target.y = offsetY;
};

const drawStar = (star: Star) => {
  if (!ctx) return;
  const { x, y, translateX, translateY, size, alpha } = star;
  ctx.save();
  ctx.translate(translateX, translateY);
  ctx.beginPath();
  ctx.arc(x, y, size, 0, Math.PI * 2);
  ctx.fillStyle = `rgba(${rgbColor}, ${alpha})`;
  ctx.fill();
  ctx.restore();
};

const animate = () => {
  if (!ctx || !container.value) return;
  const width = window.innerWidth;
  const height = window.innerHeight;

  ctx.clearRect(0, 0, width, height);

  stars.forEach((star, index) => {
    // 1. 处理透明度演变 (Fade in / Out effect at boundaries)
    // 始终基于视口坐标
    const minDist = Math.min(
      star.x + star.translateX - star.size,
      width - (star.x + star.translateX) - star.size,
      star.y + star.translateY - star.size,
      height - (star.y + star.translateY) - star.size
    );

    const edgeFactor = parseFloat(mapScale(minDist, 0, 20, 0, 1).toFixed(2));

    if (edgeFactor > 1) {
      star.alpha += 0.02;
      if (star.alpha > star.targetAlpha) star.alpha = star.targetAlpha;
    } else {
      star.alpha = star.targetAlpha * edgeFactor;
    }

    star.x += star.dx + props.vx;
    star.y += star.dy + props.vy;

    star.translateX += (target.x / (props.staticity / star.magnetism) - star.translateX) / props.ease;
    star.translateY += (target.y / (props.staticity / star.magnetism) - star.translateY) / props.ease;

    drawStar(star);

    if (
      star.x < -star.size ||
      star.x > width + star.size ||
      star.y < -star.size ||
      star.y > height + star.size
    ) {
      stars[index] = createStar(width, height);
    }
  });

  animationFrameId = requestAnimationFrame(animate);
};

onMounted(() => {
  rgbColor = hexToRgb(props.color).join(', ');
  updateSize();
  window.addEventListener('resize', updateSize);
  window.addEventListener('mousemove', updateMouseParallax);
  animate();
});

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateSize);
  window.removeEventListener('mousemove', updateMouseParallax);
  if (animationFrameId !== null) {
    cancelAnimationFrame(animationFrameId);
  }
});
</script>

<style scoped>
.starfield-wrapper {
  position: relative;
  width: 100%;
  min-height: 100%;
}

.starfield-bg {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-color: var(--bg-color, black);
}

.starfield-canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.starfield-content {
  position: relative;
  z-index: 1;
  width: 100%;
}
</style>
