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
    const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY)
    if (!refreshToken) {
      resolve()
      return
    }
    refreshAdminToken(refreshToken).then(data => {
      sessionStorage.setItem(ACCESS_TOKEN_KEY, data.token)
      // 不更新 refreshToken（仅在登录时更新）
      return getAdminInfo().then(profile => {
        adminInfo.value = { ...profile, token: data.token, refreshToken }
        isLoggedIn.value = true
      })
    }).catch(() => {
      sessionStorage.removeItem(ACCESS_TOKEN_KEY)
      localStorage.removeItem(REFRESH_TOKEN_KEY)
    }).finally(() => resolve())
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

  return {
    isLoggedIn,
    adminInfo,
    signin,
    signout,
    waitForAuth: () => authReady,
  }
})
