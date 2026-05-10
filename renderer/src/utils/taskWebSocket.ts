import type { TaskStatusResponse } from '@/api/model/editTaskModel'
import { consoleLogger } from './console'

const BASE_WS_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080').replace(/^http/, 'ws')
const MAX_RETRIES = 5
const BASE_DELAY = 1000

export function connectTaskWebSocket(
  taskId: number,
  callbacks: {
    onStatus: (status: TaskStatusResponse) => void
    onError?: (err: Event) => void
  }
): () => void {
  let ws: WebSocket | null = null
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null
  let closed = false
  let retryCount = 0

  const close = () => {
    closed = true
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    ws?.close()
    ws = null
  }

  const connect = () => {
    if (closed) return

    ws = new WebSocket(`${BASE_WS_URL}/ws/tasks/${taskId}`)

    ws.onopen = () => {
      retryCount = 0
    }

    ws.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data)
        consoleLogger.info('WS', '任务进度推送:', data)
        if (data.code === 200) {
          const status = data.data as TaskStatusResponse
          callbacks.onStatus(status)

          if (status.status === 2 || status.status === 3) {
            close()
          }
        }
      } catch {
        // ignore parse errors
      }
    }

    ws.onclose = () => {
      ws = null
      if (!closed && retryCount < MAX_RETRIES) {
        retryCount++
        const delay = BASE_DELAY * Math.pow(2, retryCount - 1)
        reconnectTimer = setTimeout(connect, delay)
      }
    }

    ws.onerror = (err: Event) => {
      callbacks.onError?.(err)
    }
  }

  connect()

  return close
}
