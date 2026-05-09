<template>
  <div class="model-setting">
    <!-- 1. 文件夹上传区域 -->
    <div class="upload-section">
      <h3 class="section-title">{{ t('batchEdit.uploadFolder') }}</h3>
      <p class="section-desc">{{ t('batchEdit.uploadFolderDesc') }}</p>

      <div class="upload-row">
        <el-upload class="custom-upload" drag action="#" :auto-upload="false" :show-file-list="false" accept=".zip"
          @change="handleZipChange">
          <div class="upload-content">
            <template v-if="filesCount > 0">
              <div class="preview-container">
                <div class="folder-status-overlay">
                  <el-icon class="folder-checked-icon">
                    <FolderChecked />
                  </el-icon>
                  <div class="selected-text">
                    <span class="count-badge">{{ filesCount }}</span> {{ t('batchEdit.imagesSelected') }}
                  </div>
                  <div class="clear-action" @click.stop="clearFiles">
                    <el-icon>
                      <Delete />
                    </el-icon>
                    {{ t('batchEdit.clearSelection') }}
                  </div>
                </div>
              </div>
            </template>
            <template v-else>
              <el-icon class="el-icon--upload">
                <Box />
              </el-icon>
              <div class="el-upload__text" v-html="t('batchEdit.dragFolder')"></div>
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
import { Box, FolderChecked, Aim, Delete } from '@element-plus/icons-vue'
import { consoleLogger } from '@/utils/console'
import { useMessage } from '@/utils/message'
import type { UploadFile } from 'element-plus'
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import JSZip from 'jszip'
import type { FilePair } from '@/api/model/batchEditModel'

// Props 定义
const props = defineProps<{
  /** 当前选中的模型 */
  selectedModel: string
  /** 模型列表 */
  modelList: Array<{
    /** 模型名称 */
    name?: string
    /** 模型描述 */
    description?: string
  }>
  /** 原始 ZIP 文件 */
  zipFile?: File
}>()

// Emits 定义
const emit = defineEmits<{
  /** 更新选中的模型 */
  (e: 'update:selectedModel', value: string): void
  /** 更新原始 ZIP 文件 */
  (e: 'update:zipFile', value: File | undefined): void
  /** 文件夹中选择的文件对 */
  (e: 'files-selected', filePairs: FilePair[]): void
  /** 触发检测 */
  (e: 'detect'): void
}>()

const msg = useMessage()
// I18n国际化
const { t } = useI18n()

// 处理检测按钮点击
const handleDetect = () => {
  emit('detect')
}

// 计算属性：模型选择的双向绑定
const selectedModelValue = computed({
  get: () => props.selectedModel,
  set: (value) => emit('update:selectedModel', value)
})

const filesCount = ref(0)

/** 允许的压缩包 MIME 类型 */
const ALLOWED_ZIP_TYPES = ['application/zip', 'application/x-zip-compressed']

/**
 * 处理压缩包上传变化
 */
const handleZipChange = async (uploadFile: UploadFile) => {
  if (!uploadFile.raw) return
  if (!ALLOWED_ZIP_TYPES.includes(uploadFile.raw.type)) {
    msg.error('仅支持 ZIP 格式的压缩包')
    return
  }

  try {
    const zip = await JSZip.loadAsync(uploadFile.raw)
    const folderAFiles: Record<string, JSZip.JSZipObject> = {}
    const folderBFiles: Record<string, JSZip.JSZipObject> = {}

    // 遍历 ZIP 文件
    zip.forEach((relativePath, file) => {
      if (file.dir) return

      const parts = relativePath.split('/')
      // 寻找路径中包含 A/ 或 B/ 的部分
      // 兼容直接根目录 A/img.png 或 data/A/img.png
      const aIdx = parts.indexOf('A')
      const bIdx = parts.indexOf('B')

      if (aIdx !== -1 && parts.length > aIdx + 1) {
        const fileName = parts.slice(aIdx + 1).join('/')
        if (fileName) folderAFiles[fileName] = file
      } else if (bIdx !== -1 && parts.length > bIdx + 1) {
        const fileName = parts.slice(bIdx + 1).join('/')
        if (fileName) folderBFiles[fileName] = file
      }
    })

    const aNames = Object.keys(folderAFiles)
    const bNames = Object.keys(folderBFiles)

    // 校验结构
    if (aNames.length === 0 || bNames.length === 0) {
      msg.error(t('batchEdit.invalidZipStructure'))
      return
    }

    if (aNames.length !== bNames.length) {
      msg.error(t('batchEdit.zipCountMismatch', { countA: aNames.length, countB: bNames.length }))
      return
    }

    const pairs: FilePair[] = []

    for (const name of aNames) {
      if (!folderBFiles[name]) {
        msg.error(t('batchEdit.zipNameMismatch', { name }))
        return
      }

      // 提取文件
      const blobA = await folderAFiles[name]!.async('blob')
      const blobB = await folderBFiles[name]!.async('blob')

      pairs.push({
        name,
        fileA: new File([blobA], `A_${name}`, { type: blobA.type }),
        fileB: new File([blobB], `B_${name}`, { type: blobB.type })
      })
    }

    filesCount.value = pairs.length
    emit('files-selected', pairs)
    emit('update:zipFile', uploadFile.raw)

  } catch (error) {
    consoleLogger.error('ZIP', '解析ZIP失败', error)
    msg.error('Error parsing ZIP file')
  }
}

/**
 * 清除已选择的文件
 */
const clearFiles = () => {
  filesCount.value = 0
  emit('files-selected', [])
  emit('update:zipFile', undefined)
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
  gap: 0px;
}

.upload-row .custom-upload {
  flex: 1;
  width: 100%;
}

:deep(.el-upload) {
  width: 100%;
}

:deep(.el-upload-dragger) {
  background-color: transparent !important;
  border: 1px dashed #333 !important;
  border-radius: 8px;
  width: 100%;
  aspect-ratio: auto;
  height: 300px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 0;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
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

.preview-container {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.folder-status-overlay {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.folder-checked-icon {
  font-size: 48px;
  color: #409eff;
}

.selected-text {
  color: var(--muted-white);
  font-size: 18px;
}

.count-badge {
  font-weight: 800;
  color: #409eff;
  font-size: 24px;
}

.clear-action {
  margin-top: 12px;
  color: var(--muted-grey);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 6px;
  transition: all 0.3s;
  font-size: 14px;
}

.clear-action:hover {
  background-color: rgba(255, 120, 117, 0.1);
  color: #ff7875;
}

.el-icon--upload {
  font-size: 48px;
  color: var(--muted-grey);
  margin-bottom: 16px;
}

.el-upload__text {
  color: var(--muted-grey);
  font-size: 14px;
}

:deep(.el-upload__text em) {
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
  color: var(--muted-white) !important;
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
