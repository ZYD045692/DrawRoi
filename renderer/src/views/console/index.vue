<template>
  <MainContainer>
    <div class="api-page-wrapper">
      <div class="api-content-layout">
        <!-- Sidebar: 3 tabs -->
        <aside class="api-sidebar">
          <div class="sidebar-sticky">
            <ul class="nav-list">
              <li class="nav-item" :class="{ active: activeTab === 'docs' }" @click="activeTab = 'docs'">
                <el-icon><Document /></el-icon>
                <span>{{ t('consolePage.sidebar.docs') }}</span>
              </li>
              <li class="nav-item" :class="{ active: activeTab === 'apikeys' }" @click="activeTab = 'apikeys'">
                <el-icon><Key /></el-icon>
                <span>{{ t('consolePage.sidebar.apiKeys') }}</span>
              </li>
              <li class="nav-item" :class="{ active: activeTab === 'models' }" @click="activeTab = 'models'">
                <el-icon><Cpu /></el-icon>
                <span>{{ t('consolePage.sidebar.models') }}</span>
              </li>
            </ul>
          </div>
        </aside>

        <!-- Right Content -->
        <main class="api-main-content">

          <!-- ==================== 文档 ==================== -->
          <div v-if="activeTab === 'docs'" class="tab-content">
            <!-- Overview -->
            <section class="doc-section">
              <h2 class="section-title">{{ t('consolePage.overview.title') }}</h2>
              <p class="section-desc">{{ t('consolePage.overview.description') }}</p>
              <div class="base-url-card">
                <div class="card-header">
                  <div class="dot-group">
                    <span class="dot red"></span>
                    <span class="dot yellow"></span>
                    <span class="dot green"></span>
                  </div>
                  <span class="card-title">{{ t('consolePage.overview.baseUrl') }}</span>
                </div>
                <div class="card-body">
                  <code>{{ BASE_URL }}</code>
                  <el-button size="small" link @click="copyText(BASE_URL)">
                    <el-icon><CopyDocument /></el-icon>
                  </el-button>
                </div>
              </div>
            </section>

            <!-- Sample Data -->
            <section class="doc-section">
              <h2 class="section-title">{{ t('consolePage.sampleData.title') }}</h2>
              <p class="section-desc">{{ t('consolePage.sampleData.description') }}</p>
              <div class="download-card">
                <div class="download-info">
                  <el-icon :size="32" color="#409eff"><Document /></el-icon>
                  <div>
                    <div class="download-name">data.zip</div>
                    <div class="download-meta">{{ t('consolePage.sampleData.meta') }}</div>
                  </div>
                </div>
                <el-button type="primary" :icon="Download" @click="downloadSampleData">
                  {{ t('consolePage.sampleData.download') }}
                </el-button>
              </div>
            </section>

            <!-- Endpoints -->
            <section class="doc-section">
              <h2 class="section-title">{{ t('consolePage.endpoints.title') }}</h2>
              <p class="section-desc">{{ t('consolePage.endpoints.description') }}</p>

              <!-- Single -->
              <div class="endpoint-block">
                <div class="endpoint-header">
                  <span class="method-badge post">POST</span>
                  <span class="endpoint-path">/drawRoi</span>
                  <span class="endpoint-mode">{{ t('consolePage.endpoints.singleMode') }}</span>
                </div>
                <p class="endpoint-desc">{{ t('consolePage.endpoints.singleDesc') }}</p>
                <h4 class="sub-title">{{ t('consolePage.endpoints.table.params') }}</h4>
                <div class="table-wrapper">
                  <table class="modern-table">
                    <thead>
                      <tr>
                        <th>{{ t('consolePage.endpoints.table.headerParam') }}</th>
                        <th>{{ t('consolePage.endpoints.table.headerType') }}</th>
                        <th>{{ t('consolePage.endpoints.table.headerRequired') }}</th>
                        <th>{{ t('consolePage.endpoints.table.headerDesc') }}</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        <td><code>Api-Key</code></td>
                        <td><span class="type-tag">Header</span></td>
                        <td><span class="required-tag">{{ t('consolePage.endpoints.table.yes') }}</span></td>
                        <td>{{ t('consolePage.endpoints.table.apiKeyDesc') }}</td>
                      </tr>
                      <tr>
                        <td><code>opt_image</code></td>
                        <td><span class="type-tag">File</span></td>
                        <td><span class="required-tag">{{ t('consolePage.endpoints.table.yes') }}</span></td>
                        <td>{{ t('consolePage.endpoints.table.optImageDesc') }}</td>
                      </tr>
                      <tr>
                        <td><code>sar_image</code></td>
                        <td><span class="type-tag">File</span></td>
                        <td><span class="required-tag">{{ t('consolePage.endpoints.table.yes') }}</span></td>
                        <td>{{ t('consolePage.endpoints.table.sarImageDesc') }}</td>
                      </tr>
                      <tr>
                        <td><code>model</code></td>
                        <td><span class="type-tag">String</span></td>
                        <td><span class="required-tag">{{ t('consolePage.endpoints.table.yes') }}</span></td>
                        <td>{{ t('consolePage.endpoints.table.modelDesc') }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <h4 class="sub-title">{{ t('consolePage.endpoints.response') }}</h4>
                <div class="response-display">
                  <div class="response-header">
                    <span class="status-dot"></span>
                    <span class="status-code">200 OK</span>
                    <span class="content-type">image/png</span>
                  </div>
                  <div class="response-content">{{ t('consolePage.endpoints.singleResponseDesc') }}</div>
                </div>
              </div>

              <!-- Batch -->
              <div class="endpoint-block">
                <div class="endpoint-header">
                  <span class="method-badge post">POST</span>
                  <span class="endpoint-path">/drawRoi</span>
                  <span class="endpoint-mode">{{ t('consolePage.endpoints.batchMode') }}</span>
                </div>
                <p class="endpoint-desc">{{ t('consolePage.endpoints.batchDesc') }}</p>
                <h4 class="sub-title">{{ t('consolePage.endpoints.table.params') }}</h4>
                <div class="table-wrapper">
                  <table class="modern-table">
                    <thead>
                      <tr>
                        <th>{{ t('consolePage.endpoints.table.headerParam') }}</th>
                        <th>{{ t('consolePage.endpoints.table.headerType') }}</th>
                        <th>{{ t('consolePage.endpoints.table.headerRequired') }}</th>
                        <th>{{ t('consolePage.endpoints.table.headerDesc') }}</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr>
                        <td><code>Api-Key</code></td>
                        <td><span class="type-tag">Header</span></td>
                        <td><span class="required-tag">{{ t('consolePage.endpoints.table.yes') }}</span></td>
                        <td>{{ t('consolePage.endpoints.table.apiKeyDesc') }}</td>
                      </tr>
                      <tr>
                        <td><code>zip_file</code></td>
                        <td><span class="type-tag">File</span></td>
                        <td><span class="required-tag">{{ t('consolePage.endpoints.table.yes') }}</span></td>
                        <td>{{ t('consolePage.endpoints.table.zipFileDesc') }}</td>
                      </tr>
                      <tr>
                        <td><code>model</code></td>
                        <td><span class="type-tag">String</span></td>
                        <td><span class="required-tag">{{ t('consolePage.endpoints.table.yes') }}</span></td>
                        <td>{{ t('consolePage.endpoints.table.modelDesc') }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <h4 class="sub-title">{{ t('consolePage.endpoints.response') }}</h4>
                <div class="response-display">
                  <div class="response-header">
                    <span class="status-dot"></span>
                    <span class="status-code">200 OK</span>
                    <span class="content-type">application/zip</span>
                  </div>
                  <div class="response-content">{{ t('consolePage.endpoints.batchResponseDesc') }}</div>
                </div>
              </div>
            </section>


            <!-- Code Samples -->
            <section class="doc-section">
              <h2 class="section-title">{{ t('consolePage.codeSamples.title') }}</h2>
              <p class="section-desc">{{ t('consolePage.codeSamples.description') }}</p>

              <!-- Single -->
              <h4 class="sub-title">{{ t('consolePage.endpoints.singleMode') }}</h4>
              <div class="code-explorer">
                <div class="explorer-tabs">
                  <div class="tab-btn" :class="{ active: singleTab === 'curl' }" @click="singleTab = 'curl'">cURL</div>
                  <div class="tab-btn" :class="{ active: singleTab === 'python' }" @click="singleTab = 'python'">Python</div>
                  <div class="tab-btn" :class="{ active: singleTab === 'node' }" @click="singleTab = 'node'">Node.js</div>
                </div>
                <div class="explorer-body">
                  <div class="code-toolbar">
                    <span class="file-name">{{ singleTab === 'curl' ? 'single.sh' : singleTab === 'python' ? 'single.py' : 'single.js' }}</span>
                    <el-button size="small" link @click="copyText(codeSnippets.single[singleTab])">
                      <el-icon><CopyDocument /></el-icon>
                    </el-button>
                  </div>
                  <div class="code-viewport">
                    <pre><code>{{ codeSnippets.single[singleTab] }}</code></pre>
                  </div>
                </div>
              </div>

              <!-- Batch -->
              <h4 class="sub-title">{{ t('consolePage.endpoints.batchMode') }}</h4>
              <div class="code-explorer">
                <div class="explorer-tabs">
                  <div class="tab-btn" :class="{ active: batchTab === 'curl' }" @click="batchTab = 'curl'">cURL</div>
                  <div class="tab-btn" :class="{ active: batchTab === 'python' }" @click="batchTab = 'python'">Python</div>
                  <div class="tab-btn" :class="{ active: batchTab === 'node' }" @click="batchTab = 'node'">Node.js</div>
                </div>
                <div class="explorer-body">
                  <div class="code-toolbar">
                    <span class="file-name">{{ batchTab === 'curl' ? 'batch.sh' : batchTab === 'python' ? 'batch.py' : 'batch.js' }}</span>
                    <el-button size="small" link @click="copyText(codeSnippets.batch[batchTab])">
                      <el-icon><CopyDocument /></el-icon>
                    </el-button>
                  </div>
                  <div class="code-viewport">
                    <pre><code>{{ codeSnippets.batch[batchTab] }}</code></pre>
                  </div>
                </div>
              </div>
            </section>
          </div>

          <!-- ==================== API Keys ==================== -->
          <div v-if="activeTab === 'apikeys'" class="tab-content">
            <section class="doc-section">
              <div class="section-header-row">
                <h2 class="section-title">{{ t('consolePage.apiKeys.title') }}</h2>
                <el-button type="primary" @click="createDialogVisible = true">
                  <el-icon><Plus /></el-icon>
                  {{ t('consolePage.apiKeys.create') }}
                </el-button>
              </div>
              <p class="section-desc">{{ t('consolePage.apiKeys.description') }}</p>

              <div class="table-wrapper">
                <table class="modern-table">
                  <thead>
                    <tr>
                      <th>{{ t('consolePage.apiKeys.table.name') }}</th>
                      <th>{{ t('consolePage.apiKeys.table.key') }}</th>
                      <th>{{ t('consolePage.apiKeys.table.createdAt') }}</th>
                      <th>{{ t('consolePage.apiKeys.table.lastUsedAt') }}</th>
                      <th>{{ t('consolePage.apiKeys.table.actions') }}</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="apiKeys.length === 0">
                      <td colspan="5" class="empty-row">{{ t('consolePage.apiKeys.empty') }}</td>
                    </tr>
                    <tr v-for="key in apiKeys" :key="key.id">
                      <td>{{ key.name }}</td>
                      <td><code>{{ key.keyValue }}</code></td>
                      <td>{{ key.createdAt }}</td>
                      <td>{{ key.lastUsedAt || '-' }}</td>
                      <td>
                        <el-button type="danger" size="small" link @click="pendingDeleteId = key.id; deleteDialogVisible = true">
                          <el-icon><Delete /></el-icon>
                        </el-button>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>

            <!-- Create Dialog -->
            <el-dialog v-model="createDialogVisible" :title="t('consolePage.apiKeys.createTitle')" width="400px" :close-on-click-modal="false" @closed="createForm.name = ''">
              <el-form label-position="top" ref="createFormRef" :model="createForm">
                <el-form-item :label="t('consolePage.apiKeys.table.name')" prop="name" :rules="[{ required: true, message: t('consolePage.apiKeys.nameRequired'), trigger: 'blur' }]">
                  <el-input v-model="createForm.name" :placeholder="t('consolePage.apiKeys.namePlaceholder')" maxlength="50" />
                </el-form-item>
              </el-form>
              <template #footer>
                <el-button @click="createDialogVisible = false">{{ t('consolePage.apiKeys.cancel') }}</el-button>
                <el-button type="primary" @click="confirmCreate">{{ t('consolePage.apiKeys.confirmCreate') }}</el-button>
              </template>
            </el-dialog>

            <!-- Create Result Dialog -->
            <el-dialog v-model="resultDialogVisible" :title="t('consolePage.apiKeys.createSuccess')" width="480px" :close-on-click-modal="false">
              <p class="result-hint">{{ t('consolePage.apiKeys.resultHint') }}</p>
              <div class="result-key-field">
                <el-input :model-value="createdKeyValue" readonly>
                  <template #append>
                    <el-button @click="copyText(createdKeyValue)">
                      <el-icon><CopyDocument /></el-icon>
                    </el-button>
                  </template>
                </el-input>
              </div>
              <template #footer>
                <el-button type="primary" @click="resultDialogVisible = false">{{ t('consolePage.apiKeys.done') }}</el-button>
              </template>
            </el-dialog>

            <!-- Delete Confirm Dialog -->
            <el-dialog v-model="deleteDialogVisible" :title="t('consolePage.apiKeys.deleteTitle')" width="400px" :close-on-click-modal="false">
              <span>{{ t('consolePage.apiKeys.deleteConfirm') }}</span>
              <template #footer>
                <el-button @click="deleteDialogVisible = false">{{ t('consolePage.apiKeys.cancel') }}</el-button>
                <el-button type="danger" @click="confirmDelete">{{ t('consolePage.apiKeys.confirmDelete') }}</el-button>
              </template>
            </el-dialog>
          </div>

          <!-- ==================== Models ==================== -->
          <div v-if="activeTab === 'models'" class="tab-content">
            <section class="doc-section">
              <h2 class="section-title">{{ t('consolePage.models.title') }}</h2>
              <p class="section-desc">{{ t('consolePage.models.description') }}</p>

              <div class="models-grid">
                <div class="model-card" v-for="m in models" :key="m.name">
                  <div class="model-card-name">{{ m.name }}</div>
                  <div class="model-card-desc">{{ m.description || t('consolePage.models.noDescription') }}</div>
                </div>
              </div>
              <div v-if="models.length === 0" class="empty-hint">
                {{ t('consolePage.models.empty') }}
              </div>
            </section>
          </div>

        </main>
      </div>
    </div>
  </MainContainer>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onActivated } from 'vue'
import { useI18n } from 'vue-i18n'
import { Document, Key, Cpu, Plus, Delete, CopyDocument, Download } from '@element-plus/icons-vue'
import { useMessage } from '@/utils/message'
import { consoleLogger } from '@/utils/console'
import { useAuthStore } from '@/stores/auth'
import MainContainer from '@/components/MainContainer.vue'
import { BASE_URL, getCodeSnippets, type CodeTab } from './index'
import { getApiKeyList, createApiKey, deleteApiKey, getModelList } from '@/api/service'
import type { ApiKeyInfo } from '@/api/model/apiKeyModel'
import type { EditModel } from '@/api/model/editModel'

const { t } = useI18n()
const msg = useMessage()
const authStore = useAuthStore()

// Tab state
const activeTab = ref<'docs' | 'apikeys' | 'models'>('docs')

// Code samples
const singleTab = ref<CodeTab>('curl')
const batchTab = ref<CodeTab>('curl')
const codeSnippets = computed(() => getCodeSnippets(''))

// API Keys
const apiKeys = ref<ApiKeyInfo[]>([])
const deleteDialogVisible = ref(false)
const pendingDeleteId = ref<number | null>(null)
const createDialogVisible = ref(false)
const createFormRef = ref()
const createForm = reactive({ name: '' })
const resultDialogVisible = ref(false)
const createdKeyValue = ref('')

// Models
const models = ref<EditModel[]>([])

const loadApiKeys = async () => {
  if (!authStore.getIsLoggedIn) return
  try { apiKeys.value = await getApiKeyList() } catch { apiKeys.value = [] }
}

const loadModels = async () => {
  try { models.value = await getModelList() } catch { models.value = [] }
}

onMounted(() => { loadApiKeys(); loadModels() })
onActivated(() => { loadApiKeys(); loadModels() })

const confirmCreate = async () => {
  if (!authStore.getIsLoggedIn) { msg.warning('请先登录'); return }
  try {
    await createFormRef.value?.validate()
  } catch { return }
  try {
    const key = await createApiKey({ name: createForm.name.trim() })
    await loadApiKeys()
    consoleLogger.info('APIKey', '创建:', createForm.name.trim())
    createdKeyValue.value = key.keyValue
    createDialogVisible.value = false
    resultDialogVisible.value = true
  } catch {
    msg.error(t('consolePage.apiKeys.createError'))
  } finally {
    createForm.name = ''
  }
}

const confirmDelete = async () => {
  if (!authStore.getIsLoggedIn) { msg.warning('请先登录'); return }
  if (pendingDeleteId.value === null) return
  const keyName = apiKeys.value.find(k => k.id === pendingDeleteId.value)?.name || `#${pendingDeleteId.value}`
  try {
    await deleteApiKey(pendingDeleteId.value)
    await loadApiKeys()
    consoleLogger.warn('APIKey', '删除:', keyName)
    msg.success(t('consolePage.apiKeys.deleteSuccess'))
  } catch {
    msg.error(t('consolePage.apiKeys.deleteError'))
  } finally {
    deleteDialogVisible.value = false
    pendingDeleteId.value = null
  }
}

const copyText = async (text: string) => {
  try {
    if (navigator.clipboard) {
      await navigator.clipboard.writeText(text)
    } else {
      const ta = document.createElement('textarea')
      ta.value = text
      ta.style.position = 'fixed'
      ta.style.opacity = '0'
      document.body.appendChild(ta)
      ta.select()
      document.execCommand('copy')
      document.body.removeChild(ta)
    }
    consoleLogger.info('APIKey', '复制到剪贴板')
    msg.success(t('consolePage.messages.copySuccess'))
  } catch {
    msg.error(t('consolePage.messages.copyError'))
  }
}

function downloadSampleData() {
  const a = document.createElement('a')
  a.href = 'data.zip'
  a.download = 'data.zip'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
}

</script>

<style scoped>
.api-page-wrapper {
  width: 100%;
  display: flex;
  flex-direction: column;
  height: calc(100vh - var(--navbar-height));
  overflow: hidden;
}

.api-content-layout {
  display: flex;
  flex: 1;
  width: 92%;
  margin: 0 auto;
  gap: 48px;
  overflow: hidden;
  padding-bottom: 60px;
}

/* Sidebar */
.api-sidebar {
  width: 240px;
  flex-shrink: 0;
}

.sidebar-sticky {
  position: sticky;
  top: 0;
}

.nav-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  margin-bottom: 4px;
  border-radius: 8px;
  color: var(--muted-grey);
  cursor: pointer;
  transition: all 0.25s;
  font-size: 17px;
  border: 1px solid transparent;
}

.nav-item:hover {
  color: #ddd;
  background: rgba(255, 255, 255, 0.03);
}

.nav-item.active {
  background: rgba(255, 255, 255, 0.08);
  color: var(--muted-white);
  border-color: rgba(255, 255, 255, 0.15);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}

/* Main */
.api-main-content {
  flex: 1;
  overflow-y: auto;
  height: 100%;
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.api-main-content::-webkit-scrollbar {
  display: none;
}

.tab-content {
  width: 100%;
}

/* Section */
.doc-section {
  margin-bottom: 40px;
}

.doc-section:last-child {
  margin-bottom: 0;
}

.section-header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.section-title {
  font-family: 'Orbitron', var(--navbar-font-family);
  font-size: 32px;
  font-weight: 700;
  background: var(--main-content-title-color);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
  letter-spacing: 2px;
  margin: 0;
}

.section-desc {
  font-size: 17px;
  color: var(--main-content-subtitle-color);
  line-height: 1.7;
  margin: 12px 0 28px;
  opacity: 0.9;
}

/* Base URL Card */
.base-url-card {
  background: rgba(20, 20, 20, 0.6);
  border: 1px solid #333;
  border-radius: 12px;
  overflow: hidden;
}

.card-header {
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid #333;
  display: flex;
  align-items: center;
  gap: 16px;
}

.dot-group { display: flex; gap: 6px; }

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.dot.red { background: #ff5f56; }
.dot.yellow { background: #ffbd2e; }
.dot.green { background: #27c93f; }

.card-title {
  font-size: 15px;
  color: var(--muted-white);
  font-weight: 600;
  opacity: 0.8;
}

.card-body {
  padding: 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #000;
}

.card-body code {
  font-family: 'JetBrains Mono', monospace;
  color: #409eff;
  font-size: 18px;
}

/* Endpoint Block */
.endpoint-block {
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid #333;
  border-radius: 16px;
  padding: 28px;
  margin-top: 20px;
}

.endpoint-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}

.method-badge {
  font-weight: 800;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 4px;
}

.method-badge.post {
  background: rgba(103, 194, 58, 0.15);
  color: #67c23a;
  border: 1px solid rgba(103, 194, 58, 0.3);
}

.endpoint-path {
  font-family: 'JetBrains Mono', monospace;
  font-size: 22px;
  color: var(--muted-white);
}

.endpoint-mode {
  font-size: 12px;
  color: #409eff;
  background: rgba(64, 158, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 600;
}

.endpoint-desc {
  color: #aaa;
  font-size: 16px;
  margin: 0 0 20px;
}

.sub-title {
  font-size: 15px;
  color: var(--muted-grey);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  margin: 28px 0 12px;
}

/* Table */
.table-wrapper {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 12px;
  border: 1px solid #333;
  overflow: hidden;
}

.modern-table {
  width: 100%;
  border-collapse: collapse;
}

.modern-table th {
  text-align: left;
  padding: 14px 20px;
  font-size: 14px;
  color: var(--muted-grey);
  border-bottom: 1px solid #333;
  background: rgba(255, 255, 255, 0.02);
}

.modern-table td {
  padding: 14px 20px;
  font-size: 16px;
  color: #aaa;
  border-bottom: 1px solid #222;
}

.type-tag {
  color: #e6a23c;
  font-family: 'JetBrains Mono', monospace;
}

.required-tag {
  color: #f56c6c;
  font-weight: 600;
}

.empty-row {
  text-align: center;
  color: #555;
  padding: 32px 20px !important;
}

/* Key cell */
.modern-table code {
  font-family: 'JetBrains Mono', monospace;
  font-size: 15px;
  color: #409eff;
}

/* Result dialog */
.result-hint {
  color: #e6a23c;
  font-size: 14px;
  margin: 0 0 16px;
  line-height: 1.5;
}

.result-key-field {
  margin-bottom: 8px;
}

/* Sample Data Download */
.download-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  background: #000;
  border-radius: 12px;
  border: 1px solid #333;
}

.download-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.download-name {
  font-size: 15px;
  font-weight: 600;
  color: #fff;
}

.download-meta {
  font-size: 13px;
  color: #888;
  margin-top: 2px;
}

/* Response */
.response-display {
  background: #000;
  border-radius: 12px;
  border: 1px solid #333;
  overflow: hidden;
}

.response-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 20px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid #333;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #67c23a;
  box-shadow: 0 0 8px #67c23a;
}

.status-code {
  color: #67c23a;
  font-weight: 700;
  font-size: 12px;
}

.content-type {
  color: #555;
  font-size: 11px;
}

.response-content {
  padding: 20px;
  color: #888;
  font-size: 16px;
  line-height: 1.6;
}

/* Code Explorer */
.code-explorer {
  background: #0d0d0d;
  border-radius: 16px;
  border: 1px solid #333;
  overflow: hidden;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
  margin-top: 16px;
}

.explorer-tabs {
  display: flex;
  background: #1a1a1a;
  padding: 4px;
  gap: 4px;
}

.tab-btn {
  padding: 8px 24px;
  font-size: 15px;
  color: #666;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.2s;
}

.tab-btn:hover { color: #aaa; }

.tab-btn.active {
  background: #2d2d2d;
  color: #fff;
}

.code-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  background: #111;
  border-bottom: 1px solid #222;
}

.file-name {
  font-family: 'JetBrains Mono', monospace;
  font-size: 14px;
  color: #555;
}

.code-viewport {
  padding: 28px;
  overflow-x: auto;
}

.code-viewport pre { margin: 0; }

.code-viewport code {
  font-family: 'JetBrains Mono', monospace;
  font-size: 15px;
  line-height: 1.7;
  color: #9cdcfe;
}

/* Models Grid */
.models-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}

.model-card {
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid #333;
  border-radius: 12px;
  padding: 20px;
  transition: border-color 0.3s;
}

.model-card:hover {
  border-color: rgba(64, 158, 255, 0.4);
}

.model-card-name {
  font-family: 'JetBrains Mono', monospace;
  font-size: 18px;
  color: #409eff;
  font-weight: 600;
  margin-bottom: 8px;
}

.model-card-desc {
  font-size: 15px;
  color: #888;
  line-height: 1.5;
}

.empty-hint {
  text-align: center;
  color: #555;
  padding: 48px 0;
  font-size: 16px;
}
</style>
