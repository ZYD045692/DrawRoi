import axios from 'axios'
import type { AxiosError, InternalAxiosRequestConfig } from 'axios'
// ElMessage 由 unplugin-auto-import 自动注入

export const BASE_URL = 'http://localhost:8080'

const ACCESS_TOKEN_KEY = 'drawroi_admin_token'
const REFRESH_TOKEN_KEY = 'drawroi_admin_refresh'

const request = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
})

// 请求拦截器：从 sessionStorage 读取 accessToken
request.interceptors.request.use(
  (config) => {
    const token = sessionStorage.getItem(ACCESS_TOKEN_KEY)
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 刷新 token 相关状态
let isRefreshing = false
let failedQueue: Array<{ resolve: (token: string) => void; reject: (error: Error) => void }> = []

function processQueue(error: Error | null, token: string | null) {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token!)
    }
  })
  failedQueue = []
}

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    const data = response.data
    if (response.config.responseType === 'blob' || response.config.responseType === 'arraybuffer') {
      return response.data
    }
    if (data && typeof data.code === 'number') {
      if (data.code === 200 || data.code === 201) {
        return data.data
      }
      return Promise.reject(new Error(data.message || '请求失败'))
    }
    return data
  },
  async (error: AxiosError) => {
    const response = error.response
    if (!response) {
      return Promise.reject(error)
    }

    const status = response.status
    const data = response.data as Record<string, unknown> | undefined
    const message = (typeof data === 'object' && data?.message as string) || error.message || '请求失败'

    if (status === 401) {
      const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

      // 不重试 refresh/login 请求本身
      const url = originalRequest.url || ''
      if (url.includes('/refresh') || url.includes('/login')) {
        sessionStorage.removeItem(ACCESS_TOKEN_KEY)
        localStorage.removeItem(REFRESH_TOKEN_KEY)
        if (!window.location.hash.includes('#/login')) {
          window.location.href = './#/login'
        }
        return Promise.reject(new Error(message))
      }

      // 已经在重试中，排队等待
      if (isRefreshing) {
        return new Promise<string>((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        }).then(token => {
          originalRequest.headers.Authorization = `Bearer ${token}`
          return request(originalRequest)
        })
      }

      // 首次 401，尝试 refresh
      if (!originalRequest._retry) {
        originalRequest._retry = true
        const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY)

        if (!refreshToken) {
          sessionStorage.removeItem(ACCESS_TOKEN_KEY)
          window.location.href = './#/login'
          return Promise.reject(new Error(message))
        }

        isRefreshing = true
        try {
          // 用原生 axios 调 refresh，避免拦截器递归
          const response = await axios.post(`${BASE_URL}/admin/refresh`, { refreshToken })
          const result = response.data.data
          const newToken = result.token
          const newRefreshToken = result.refreshToken

          sessionStorage.setItem(ACCESS_TOKEN_KEY, newToken)
          localStorage.setItem(REFRESH_TOKEN_KEY, newRefreshToken)

          processQueue(null, newToken)
          originalRequest.headers.Authorization = `Bearer ${newToken}`
          return request(originalRequest)
        } catch (refreshError) {
          processQueue(refreshError as Error, null)
          sessionStorage.removeItem(ACCESS_TOKEN_KEY)
          localStorage.removeItem(REFRESH_TOKEN_KEY)
          window.location.href = './#/login'
          return Promise.reject(refreshError)
        } finally {
          isRefreshing = false
        }
      }
    }

    return Promise.reject(new Error(message))
  }
)

export default request
