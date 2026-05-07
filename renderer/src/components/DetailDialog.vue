<template>
  <el-dialog v-model="visible" :width="width" destroy-on-close class="premium-inspection-dialog" align-center>
    <!-- 主展示区域：包含工业边框的容器 -->
    <div class="inspection-layout">
      <!-- 负责关闭的叉号 (内置封装) -->
      <el-icon class="workstation-close-btn" @click="visible = false">
        <Close />
      </el-icon>

      <!-- 顶部信息区 (已封装结构，内容由 Slot 传入) -->
      <div class="dialog-header-in-box">
        <div class="header-main">
          <div class="icon-orb">
            <el-icon>
              <slot name="icon">
                <Files />
              </slot>
            </el-icon>
          </div>
          <div class="title-group">
            <h3 class="workstation-title">
              <slot name="title"></slot>
            </h3>
            <div class="header-meta">
              <span class="meta-badge model">
                <span class="label">{{ t('taskHistoryPage.inspection.model') }}:</span>
                <span class="value">
                  <slot name="model"></slot>
                </span>
              </span>
              <span class="meta-badge date">
                <span class="label">{{ t('taskHistoryPage.inspection.timestamp') }}:</span>
                <span class="value">
                  <slot name="time"></slot>
                </span>
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 核心业务内容插槽 -->
      <div class="workstation-content">
        <slot></slot>
      </div>
    </div>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Files, Close } from '@element-plus/icons-vue'

const { t } = useI18n()

const props = defineProps<{
  modelValue: boolean
  width?: string
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})
</script>

<style>
/* —— 工作站基础布局全域样式 —— */
.premium-inspection-dialog.el-dialog {
  background: rgba(8, 8, 8, 0.98) !important;
  backdrop-filter: blur(40px) saturate(150%) !important;
  -webkit-backdrop-filter: blur(40px) saturate(150%) !important;
  border: 1px solid rgba(255, 255, 255, 0.05) !important;
  border-radius: 12px !important;
  box-shadow: 0 0 100px rgba(0, 0, 0, 0.9) !important;
  padding: 0 !important;
}

.premium-inspection-dialog .el-dialog__header {
  display: none !important;
}

.premium-inspection-dialog .el-dialog__body {
  padding: 0 !important;
  background: transparent !important;
}

/* —— 业务变量 —— */
.premium-inspection-dialog {
  --neon-blue: #00f2fe;
  --neon-green: #00f5a0;
  --panel-bg: rgba(13, 13, 13, 0.95);
  --border-color: rgba(255, 255, 255, 0.08);
}

/* —— 主布局规划 —— */
.inspection-layout {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 24px;
  height: 70vh;
  width: 100%;
  box-sizing: border-box;
  border: 2px solid var(--muted-grey);
  border-radius: 8px;
  padding: 32px;
  background: rgba(0, 0, 0, 0.4);
  overflow: hidden;
  /* 防止内容撑开弹窗 */
}

/* —— 基础关闭按钮 —— */
.workstation-close-btn {
  position: absolute;
  top: 24px;
  right: 24px;
  font-size: 20px;
  color: #666;
  cursor: pointer;
  z-index: 100;
  transition: all 0.3s;
}

.workstation-close-btn:hover {
  color: #fff;
  transform: rotate(90deg);
}

.dialog-header-in-box {
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.header-main {
  display: flex;
  align-items: flex-start;
  gap: 20px;
}

.icon-orb {
  width: 48px;
  height: 48px;
  background: radial-gradient(circle, rgba(64, 158, 255, 0.1) 0%, transparent 70%);
  border: 1px solid rgba(64, 158, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #409eff;
  font-size: 36px;
}

.workstation-title {
  margin: 0;
  font-family: 'Orbitron', 'Inter', sans-serif;
  font-size: 22px;
  font-weight: 700;
  color: #ddd;
  letter-spacing: 1px;
  padding-left: 10px;
  /* Align with meta-badge padding */
}

.header-meta {
  display: flex;
  gap: 16px;
  margin-top: 6px;
}

.meta-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.02);
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-family: 'JetBrains Mono', monospace;
  border: 1px solid rgba(255, 255, 255, 0.03);
}

.meta-badge .label {
  color: #999;
}

.meta-badge .value {
  color: #eee;
  font-weight: 700;
}

.workstation-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}
</style>
