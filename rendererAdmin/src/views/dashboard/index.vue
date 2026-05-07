<template>
  <div class="dashboard">
    <div class="stats-row">
      <el-card class="stat-card" shadow="never" :body-style="{ padding: '24px' }">
        <div class="stat-body">
          <div class="stat-icon blue">
            <el-icon :size="24"><UserFilled /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.totalUsers }}</div>
            <div class="stat-label">总用户数</div>
          </div>
        </div>
      </el-card>

      <el-card class="stat-card" shadow="never" :body-style="{ padding: '24px' }">
        <div class="stat-body">
          <div class="stat-icon green">
            <el-icon :size="24"><DocumentChecked /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.totalTasks }}</div>
            <div class="stat-label">总任务数</div>
          </div>
        </div>
      </el-card>

      <el-card class="stat-card" shadow="never" :body-style="{ padding: '24px' }">
        <div class="stat-body">
          <div class="stat-icon orange">
            <el-icon :size="24"><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.pendingTasks + stats.processingTasks }}</div>
            <div class="stat-label">进行中</div>
          </div>
        </div>
      </el-card>

      <el-card class="stat-card" shadow="never" :body-style="{ padding: '24px' }">
        <div class="stat-body">
          <div class="stat-icon purple">
            <el-icon :size="24"><CircleCheck /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.completedTasks }}</div>
            <div class="stat-label">已完成</div>
          </div>
        </div>
      </el-card>
    </div>

    <div class="dashboard-row single">
      <el-card class="chart-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="card-title">模型使用排行</span>
          </div>
        </template>
        <v-chart class="chart" :option="modelUsageChartOption" autoresize />
      </el-card>
    </div>

    <div class="dashboard-row">
      <el-card class="chart-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="card-title">任务类型分布</span>
          </div>
        </template>
        <v-chart class="chart" :option="typeChartOption" autoresize />
      </el-card>

      <el-card class="chart-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span class="card-title">任务状态分布</span>
          </div>
        </template>
        <v-chart class="chart" :option="statusChartOption" autoresize />
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { UserFilled, DocumentChecked, Timer, CircleCheck } from '@element-plus/icons-vue'
import { getSystemStats } from '@/api/service'

// ECharts 按需导入
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart, BarChart } from 'echarts/charts'
import { TooltipComponent, LegendComponent, TitleComponent, GridComponent, GraphicComponent } from 'echarts/components'
import VChart from 'vue-echarts'

use([CanvasRenderer, PieChart, BarChart, TooltipComponent, LegendComponent, TitleComponent, GridComponent, GraphicComponent])

const stats = ref({
  totalUsers: 0, totalTasks: 0, totalSingleTasks: 0, totalBatchTasks: 0,
  pendingTasks: 0, processingTasks: 0, completedTasks: 0, failedTasks: 0,
  modelUsage: [] as { modelName: string; count: number }[],
})

// 任务类型分布 — 饼图
const typeChartOption = computed(() => ({
  tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
  legend: { bottom: 0, textStyle: { color: '#595959' } },
  color: ['#5470c6', '#3ba272'],
  series: [{
    type: 'pie',
    radius: ['45%', '70%'],
    center: ['50%', '45%'],
    avoidLabelOverlap: true,
    itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 3 },
    label: { show: true, formatter: '{b}\n{d}%', color: '#595959' },
    emphasis: { label: { fontSize: 18, fontWeight: 'bold' }, scale: true, scaleSize: 6 },
    data: [
      { value: stats.value.totalSingleTasks, name: '单图检测' },
      { value: stats.value.totalBatchTasks, name: '批量检测' },
    ],
  }],
}))

// 任务状态分布 — 环形图，中心显示总数
const statusChartOption = computed(() => ({
  tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
  legend: { bottom: 0, textStyle: { color: '#595959' } },
  color: ['#b0b0b0', '#5470c6', '#3ba272', '#e54d4d'],
  series: [{
    type: 'pie',
    radius: ['50%', '72%'],
    center: ['50%', '42%'],
    avoidLabelOverlap: true,
    itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 3 },
    label: { show: true, formatter: '{b}: {c}', color: '#595959' },
    emphasis: { label: { fontSize: 18, fontWeight: 'bold' }, scale: true, scaleSize: 6 },
    data: [
      { value: stats.value.pendingTasks, name: '待处理' },
      { value: stats.value.processingTasks, name: '处理中' },
      { value: stats.value.completedTasks, name: '已完成' },
      { value: stats.value.failedTasks, name: '失败' },
    ],
  }],
  graphic: [{
    type: 'text',
    left: 'center',
    top: '36%',
    style: {
      text: `${stats.value.totalTasks}`,
      fontSize: 32,
      fontWeight: 'bold',
      fill: '#303133',
      textAlign: 'center',
    },
  }, {
    type: 'text',
    left: 'center',
    top: '48%',
    style: {
      text: '总任务',
      fontSize: 14,
      fill: '#909399',
      textAlign: 'center',
    },
  }],
}))

// 模型使用排行 — 柱状图
const modelUsageChartOption = computed(() => {
  const data = stats.value.modelUsage || []
  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, backgroundColor: '#fff', borderColor: '#e0e0e0', textStyle: { color: '#303133' }, extraCssText: 'box-shadow: 0 4px 16px rgba(0,0,0,0.08); border-radius: 8px;' },
    grid: { left: '3%', right: '8%', bottom: '3%', top: '8%', containLabel: true },
    xAxis: { type: 'value', axisLine: { show: false }, axisTick: { show: false }, splitLine: { lineStyle: { color: '#f0f0f0' } } },
    yAxis: {
      type: 'category',
      data: data.map(d => d.modelName).reverse(),
      axisLabel: { color: '#595959', fontWeight: 500 },
      axisLine: { show: false },
      axisTick: { show: false },
    },
    series: [{
      type: 'bar',
      data: data.map(d => d.count).reverse(),
      barMaxWidth: 28,
      itemStyle: {
        borderRadius: [0, 6, 6, 0],
        color: '#5470c6',
      },
      label: { show: true, position: 'right', color: '#595959', fontSize: 13, fontWeight: 500 },
    }],
  }
})

onMounted(async () => {
  try { stats.value = await getSystemStats() } catch { /* */ }
})
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.stat-card {
  border-radius: 12px;
  border: 1px solid #eee;
  transition: box-shadow 0.3s, transform 0.3s;
}

.stat-card:hover {
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.06);
  transform: translateY(-2px);
}

.stat-body {
  display: flex;
  align-items: center;
  gap: 18px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon.blue { background: #ecf3ff; color: #5470c6; }
.stat-icon.green { background: #ebf6f0; color: #3ba272; }
.stat-icon.orange { background: #fff4e8; color: #f08c2e; }
.stat-icon.purple { background: #f3ecff; color: #7b61c4; }

.stat-value {
  font-size: 30px;
  font-weight: 700;
  color: #303133;
  line-height: 1.2;
  letter-spacing: -0.5px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.dashboard-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.dashboard-row.single {
  grid-template-columns: 1fr;
}

.chart-card {
  border-radius: 12px;
  border: 1px solid #eee;
  transition: box-shadow 0.3s;
}

.chart-card:hover {
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.05);
}

.card-header {
  font-size: 17px;
  font-weight: 600;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 8px;
}

.card-header::before {
  content: '';
  width: 4px;
  height: 18px;
  border-radius: 2px;
  background: #5470c6;
}

.chart {
  width: 100%;
  height: 340px;
}
</style>
