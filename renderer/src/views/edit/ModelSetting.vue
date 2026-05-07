<template>
  <div class="model-setting">
    <!-- 1. 图像上传区域 -->
    <div class="upload-section">
      <h3 class="section-title">{{ t('editPage.imageUpload') }}</h3>
      <p class="section-desc">{{ t('editPage.uploadDesc') }}</p>

      <div class="upload-row">
        <!-- 光学图像上传组件 -->
        <el-upload class="custom-upload" drag action="#" :auto-upload="false" :show-file-list="false"
          accept=".jpg,.jpeg,.png,.tif,.tiff,.webp"
          @change="(file: UploadFile) => handleImageChange(file, 'opt')">
          <div class="upload-content">
            <div class="upload-label">{{ t('editPage.optLabel') }}</div>
            <template v-if="optImagePreview">
              <div class="preview-container">
                <img :src="optImagePreview" class="upload-preview" />
                <div class="delete-button" @click.stop="clearImage('opt')">
                  <el-icon>
                    <Delete />
                  </el-icon>
                </div>
              </div>
            </template>
            <template v-else>
              <el-icon class="el-icon--upload">
                <Upload />
              </el-icon>
              <div class="el-upload__text" v-html="t('editPage.dragUpload')"></div>
            </template>
          </div>
        </el-upload>

        <!-- SAR图像上传组件 -->
        <el-upload class="custom-upload" drag action="#" :auto-upload="false" :show-file-list="false"
          accept=".jpg,.jpeg,.png,.tif,.tiff,.webp"
          @change="(file: UploadFile) => handleImageChange(file, 'sar')">
          <div class="upload-content">
            <div class="upload-label">{{ t('editPage.sarLabel') }}</div>
            <template v-if="sarImagePreview">
              <div class="preview-container">
                <img :src="sarImagePreview" class="upload-preview" />
                <div class="delete-button" @click.stop="clearImage('sar')">
                  <el-icon>
                    <Delete />
                  </el-icon>
                </div>
              </div>
            </template>
            <template v-else>
              <el-icon class="el-icon--upload">
                <Upload />
              </el-icon>
              <div class="el-upload__text" v-html="t('editPage.dragUpload')"></div>
            </template>
          </div>
        </el-upload>
      </div>
    </div>

    <!-- 2. 模型选择区域 -->
    <div class="model-section">
      <h3 class="section-title">{{ t('editPage.model') }}</h3>
      <p class="section-desc">{{ t('editPage.selectModel') }}</p>

      <el-select v-model="selectedModelValue" :placeholder="t('editPage.selectModel')" class="custom-select"
        size="large" :teleported="false">
        <el-option v-for="model in props.modelList" :key="model.name" :label="model.name" :value="model.name">
          <div class="option-content">
            <div class="option-title">{{ model.name }}</div>
            <div class="option-desc">{{ model.description }}</div>
          </div>
        </el-option>
      </el-select>
    </div>

    <!-- 3. 检测按钮区域 -->
    <div class="detect-section">
      <el-button type="primary" class="detect-btn" @click="handleDetect">
        <el-icon>
          <Aim />
        </el-icon>
        {{ t('editPage.detect') }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Upload, Delete, Aim } from '@element-plus/icons-vue'
import type { UploadFile } from 'element-plus'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { message } from '@/utils/message'

// Props 定义
const props = defineProps<{
  /** 光学图像预览地址 */
  optImagePreview: string
  /** SAR图像预览地址 */
  sarImagePreview: string
  /** 当前选中的模型 */
  selectedModel: string
  /** 模型列表 */
  modelList: Array<{
    /** 模型名称 */
    name?: string
    /** 模型描述 */
    description?: string
  }>
  /** 光学图像原始文件 */
  optFile?: File
  /** SAR图像原始文件 */
  sarFile?: File
}>()

// Emits 定义
const emit = defineEmits<{
  /** 更新光学图像预览 */
  (e: 'update:optImagePreview', value: string): void
  /** 更新SAR图像预览 */
  (e: 'update:sarImagePreview', value: string): void
  /** 更新选中的模型 */
  (e: 'update:selectedModel', value: string): void
  /** 更新光学图像原始文件 */
  (e: 'update:optFile', value: File | undefined): void
  /** 更新SAR图像原始文件 */
  (e: 'update:sarFile', value: File | undefined): void
  /** 触发检测 */
  (e: 'detect'): void
}>()

// I18n国际化
const { t } = useI18n()

const selectedModelValue = computed({
  get: () => props.selectedModel,
  set: (value) => emit('update:selectedModel', value)
})

/** 支持的图片格式 */
const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/tiff', 'image/webp']
const MAX_FILE_SIZE = 20 * 1024 * 1024

// 处理检测按钮点击
const handleDetect = () => {
  emit('detect')
}

/**
 * 检测图片格式是否合法
 */
const isValidImage = (file: File) => ALLOWED_IMAGE_TYPES.includes(file.type)

/**
 * 处理图像上传变化
 * @param file 上传的文件对象
 * @param type 图像类型：'opt'（光学）或 'sar'（SAR）
 */
const handleImageChange = (file: UploadFile, type: 'opt' | 'sar') => {
  if (!file.raw) return
  if (!isValidImage(file.raw)) {
    message.error('仅支持 JPG、PNG、TIF 或 WebP 格式的图片')
    return
  }
  if (file.raw.size > MAX_FILE_SIZE) {
    message.error('文件大小不能超过 20MB')
    return
  }
  // 创建图像预览URL
  const objectUrl = URL.createObjectURL(file.raw)
  if (type === 'opt') {
    emit('update:optImagePreview', objectUrl)
    emit('update:optFile', file.raw)
  } else {
    emit('update:sarImagePreview', objectUrl)
    emit('update:sarFile', file.raw)
  }
}

/**
 * 清除图像预览
 * @param type 图像类型：'opt'（光学）或 'sar'（SAR）
 */
const clearImage = (type: 'opt' | 'sar') => {
  if (type === 'opt') {
    emit('update:optImagePreview', '')
    emit('update:optFile', undefined)
  } else {
    emit('update:sarImagePreview', '')
    emit('update:sarFile', undefined)
  }
}
</script>

<style scoped>
.model-setting {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0px;
  font-family: var(--navbar-font-family);
}

.upload-section,
.model-section,
.detect-section {
  display: flex;
  flex-direction: column;
  padding: 0;
}

.detect-section {
  margin-top: 24px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  /* margin: 0 0 8px 0; */
  margin: 0;
  padding: 0;
  color: var(--muted-white);
}

.section-desc {
  font-size: 16px;
  color: var(--muted-grey);
  margin: 0;
}

.upload-row {
  display: flex;
  gap: 20px;
}

.upload-row .custom-upload {
  flex: 1;
}

:deep(.el-upload-dragger) {
  background-color: transparent !important;
  border: 1px dashed #333 !important;
  border-radius: 8px;
  aspect-ratio: 1/1;
  transition: border-color 0.3s;
  height: auto;
  box-sizing: border-box;
}

:deep(.el-upload-dragger:hover) {
  border-color: #666 !important;
}

.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  position: relative;
}

.upload-label {
  font-size: 16px;
  font-weight: 600;
  color: var(--muted-white);
  margin-bottom: 12px;
  z-index: 10;
}

.preview-container {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  border-radius: 8px;
  overflow: hidden;
  z-index: 5;
}

.upload-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
}


.delete-button:hover {
  background-color: #ff7875;
}

.el-icon--upload {
  font-size: 32px;
  color: var(--muted-grey);
  margin-bottom: 16px;
}

.el-upload__text {
  color: var(--muted-grey);
  font-size: 14px;
}

.el-upload__text em {
  color: #409eff;
  font-style: normal;
}

.custom-select {
  width: 100%;
}

:deep(.el-select__wrapper) {
  background-color: transparent !important;
  box-shadow: none !important;
  border: 1px dashed #333 !important;
  border-radius: 8px;
  min-height: 40px;
  padding: 0 24px !important;
}

:deep(.el-select__wrapper:hover) {
  background-color: transparent !important;
  border-color: #666 !important;
}

:deep(.el-select__wrapper.is-focused) {
  background-color: transparent !important;
  box-shadow: none !important;
}

:deep(.el-select__wrapper.is-hovering) {
  background-color: transparent !important;
}

:deep(.el-select__input) {
  color: var(--muted-white) !important;
  background-color: transparent !important;
  caret-color: transparent !important;
}

:deep(.el-select__placeholder) {
  color: var(--muted-white) !important;
}

:deep(.el-select__placeholder.is-transparent) {
  color: #aaa !important;
}

:deep(.el-select__caret) {
  color: var(--muted-white) !important;
}

:deep(.el-select__popper) {
  background-color: transparent !important;
  border: none !important;
}

:deep(.el-popper) {
  background-color: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

:deep(.el-popper__arrow) {
  display: none !important;
}

:deep(.el-select-dropdown) {
  background-color: rgba(30, 30, 30, 0.4) !important;
  backdrop-filter: blur(10px) !important;
  -webkit-backdrop-filter: blur(10px) !important;
  border: 1px solid #333 !important;
  border-radius: 8px !important;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5) !important;
}

:deep(.el-select-dropdown__list) {
  background-color: transparent !important;
  padding: 0 !important;
  margin: 0 !important;
}

:deep(.el-select-dropdown__wrap) {
  background-color: transparent !important;
  border-radius: 8px !important;
}

:deep(.el-scrollbar) {
  background-color: transparent !important;
}

:deep(.el-scrollbar__view) {
  background-color: transparent !important;
}

:deep(.el-select-dropdown__item) {
  color: var(--muted-white)s !important;
  background-color: transparent !important;
  padding: 12px 16px !important;
  height: auto !important;
  line-height: normal !important;
}

:deep(.el-select-dropdown__item.selected) {
  background-color: #409eff !important;
  color: var(--muted-white) !important;
  font-weight: normal !important;
}

:deep(.el-select-dropdown__item:hover) {
  background-color: #333 !important;
}

:deep(.el-select-dropdown__item.hover) {
  background-color: #333 !important;
}

.option-content {
  padding: 0 8px !important;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.option-title {
  font-weight: 600;
  color: var(--muted-white);
  font-size: 14px;
}

.option-desc {
  font-size: 12px;
  color: var(--muted-grey);
}

.detect-btn {
  height: 42px;
  width: 100%;
  padding: 0 24px;
  border-radius: 8px;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.5px;
  background-color: rgba(250, 250, 250, 0.9);
  background-image: linear-gradient(to right, #ffffff66, #ffffff, #ffffff66);
  border: none;
  display: flex;
  gap: 6px;
  transition: var(--animation-3s);
  color: var(--navbar-home-font-color);
  justify-content: center;
}

.detect-btn:hover {
  transform: translateY(-2px);
  background-color: rgb(111, 111, 111) !important;
  color: var(--navbar-home-font-color) !important;
  box-shadow: 0 3px 8px rgba(0, 242, 254, 0.4);
}

.detect-btn :deep(.el-icon) {
  margin-right: 4px;
  font-size: 20px;
}
</style>
