import { ref } from 'vue'
import { defineStore } from 'pinia'
import type { AdminAuthInfo } from '@/api/service/authService'
import { getAdminInfo, refreshAdminToken } from '@/api/service'

const ACCESS_TOKEN_KEY = 'drawroi_admin_token'
const REFRESH_TOKEN_KEY = 'drawroi_admin_refresh'

export const useAdminAuthStore = defineStore('adminAuth', () => {
  const isLoggedIn = ref(false)
  const adminInfo = ref<AdminAuthInfo | null>(null)

  const authReady = new Promise<void>((resolve) => {
    const accessToken = sessionStorage.getItem(ACCESS_TOKEN_KEY)
    if (accessToken) {
      getAdminInfo().then(profile => {
        const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY) || ''
        adminInfo.value = { ...profile, token: accessToken, refreshToken }
        isLoggedIn.value = true
      }).catch(() => {
        sessionStorage.removeItem(ACCESS_TOKEN_KEY)
        localStorage.removeItem(REFRESH_TOKEN_KEY)
      }).finally(() => resolve())
    } else {
      const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY)
      if (refreshToken) {
        refreshAdminToken(refreshToken).then(data => {
          sessionStorage.setItem(ACCESS_TOKEN_KEY, data.token)
          localStorage.setItem(REFRESH_TOKEN_KEY, data.refreshToken)
          return getAdminInfo().then(profile => {
            adminInfo.value = { ...profile, token: data.token, refreshToken: data.refreshToken }
            isLoggedIn.value = true
          })
        }).catch(() => {
          sessionStorage.removeItem(ACCESS_TOKEN_KEY)
          localStorage.removeItem(REFRESH_TOKEN_KEY)
        }).finally(() => resolve())
      } else {
        resolve()
      }
    }
  })

  function signin(userData: AdminAuthInfo) {
    isLoggedIn.value = true
    adminInfo.value = userData
    sessionStorage.setItem(ACCESS_TOKEN_KEY, userData.token)
    localStorage.setItem(REFRESH_TOKEN_KEY, userData.refreshToken)
  }

  function signout() {
    isLoggedIn.value = false
    adminInfo.value = null
    sessionStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  }

  // 页面关闭前同步 refreshToken 到 localStorage
  if (typeof window !== 'undefined') {
    const persistRefreshToken = () => {
      if (adminInfo.value?.refreshToken) {
        localStorage.setItem(REFRESH_TOKEN_KEY, adminInfo.value.refreshToken)
      }
    }
    window.addEventListener('beforeunload', persistRefreshToken)
    window.addEventListener('pagehide', persistRefreshToken)
  }

  return {
    isLoggedIn,
    adminInfo,
    signin,
    signout,
    waitForAuth: () => authReady,
  }
})
