import 'element-plus/theme-chalk/el-message.css'
import { ElMessage } from 'element-plus'
import type { MessageParams } from 'element-plus'

type MessageType = 'success' | 'warning' | 'error' | 'info'

const recentMessages = new Map<string, number>()
const DEDUP_WINDOW = 3000 // 3秒内同样消息不重复弹出

function show(type: MessageType, message: string, dedup = true) {
  if (dedup) {
    const last = recentMessages.get(message)
    if (last && Date.now() - last < DEDUP_WINDOW) return
    recentMessages.set(message, Date.now())
  }
  ElMessage[type](message)
}

export function useMessage() {
  return {
    success: (msg: string) => show('success', msg),
    warning: (msg: string) => show('warning', msg),
    error:   (msg: string) => show('error', msg),
    info:    (msg: string) => show('info', msg),
    raw:     (options: MessageParams) => ElMessage(options),
  }
}

// 全局单例，非组件场景直接用
export const message = {
  success: (msg: string) => show('success', msg),
  warning: (msg: string) => show('warning', msg),
  error:   (msg: string) => show('error', msg),
  info:    (msg: string) => show('info', msg),
}
