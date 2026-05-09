<template>
  <div class="main">
    <div class="content-container">
      <div class="number-list">
        <p v-for="num in numberList" :key="num">{{ num }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const numberList = Array.from({ length: 1000 }, (_, index) => index + 1);
</script>

<style scoped>
.main {
  position: absolute;
  flex-direction: column;
  inset: 0;
  display: flex;
  width: 100%;
  height: 100%;
  justify-content: flex-start;
  box-sizing: border-box;
  align-items: center;
  overflow: auto;
  /* 隐藏滚动条但保持滚动功能 */
  -ms-overflow-style: none;
  /* IE and Edge */
  scrollbar-width: none;
  /* Firefox */
}

/* 隐藏 WebKit 浏览器的滚动条 */
.main::-webkit-scrollbar {
  display: none;
}

/* 内容容器，初始位置在 navbar 下方 */
.content-container {
  /* margin-top: var(--navbar-height); */
  /* padding: var(--navbar-height);; */
  background-image: url('@/assets/background.avif');
  background-size: 100% auto;
  /* 宽度100%，高度自动 */
  background-repeat: repeat;
  /* 允许图片重复 */
  background-position: center;
  width: 100%;
  height: fit-content;
  /* 与 navbar 高度一致 */
  box-sizing: border-box;
}

/* 核心：数字列表居中样式 */
.number-list {
  display: flex;
  flex-wrap: wrap;
  /* 数字过多自动换行 */
  justify-content: center;
  /* 数字水平居中 */
  align-items: center;
  /* 数字垂直居中 */
  gap: 8px;
  /* 每个数字之间的间距 */
  width: 100%;
  /* 撑满宽度，居中效果更明显 */
  padding: 0 20px;
  /* 左右内边距，避免贴边 */
  color: transparent !important;
}

/* 可选：优化单个数字的显示，让数字在<p>标签内也居中 */
.number-list p {
  margin: 0;
  /* 清除p标签默认外边距 */
  padding: 4px 12px;
  /* 内边距，数字不贴边 */
  text-align: center;
  /* 文字水平居中 */
  min-width: 30px;
  /* 固定最小宽度，排版更整齐 */
}
</style>
