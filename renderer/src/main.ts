import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { ElMessage } from 'element-plus'
import 'element-plus/es/components/message/style/css'

import App from './App.vue'
import router from './router'
import i18n from './i18n'
import { consoleLogger } from './utils/console'

declare const __APP_VERSION__: string
consoleLogger.info('App', `DrawROI v${__APP_VERSION__}`)

;(ElMessage as unknown as Record<string, unknown>).zIndex = 99999
createApp(App).use(createPinia()).use(i18n).use(router).mount('#app')
