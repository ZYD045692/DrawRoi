import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import type { UserInfo } from '../api/model/userInfoModel'
import { getCurrentUser, refreshUserToken } from '@/api/service'
import { message } from '@/utils/message'

const ACCESS_TOKEN_KEY = 'drawroi_user_token'
const REFRESH_TOKEN_KEY = 'drawroi_user_refresh'

export const useAuthStore = defineStore('auth', () => {
  const isLoggedIn = ref(false)
  const userInfo = ref<UserInfo | null>(null)
  const isUserInfoVisible = ref(false)
  const isAuthVisible = ref(false)
  const getIsLoggedIn = computed(() => isLoggedIn.value)

  // 验证 token 并恢复登录状态
  const authReady = new Promise<void>((resolve) => {
    const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY)
    if (!refreshToken) {
      resolve()
      return
    }
    refreshUserToken(refreshToken).then(data => {
      sessionStorage.setItem(ACCESS_TOKEN_KEY, data.token)
      // 不更新 refreshToken（仅在登录时更新）
      return getCurrentUser().then(profile => {
        userInfo.value = profile
        isLoggedIn.value = true
      })
    }).catch(() => {
      sessionStorage.removeItem(ACCESS_TOKEN_KEY)
      localStorage.removeItem(REFRESH_TOKEN_KEY)
    }).finally(() => resolve())
  })

  function signin(userData: UserInfo & { token?: string; refreshToken?: string }) {
    isLoggedIn.value = true
    userInfo.value = userData
    if (userData.token) {
      sessionStorage.setItem(ACCESS_TOKEN_KEY, userData.token)
    }
    if (userData.refreshToken) {
      localStorage.setItem(REFRESH_TOKEN_KEY, userData.refreshToken)
    }
  }

  function signout() {
    isLoggedIn.value = false
    userInfo.value = null
    isUserInfoVisible.value = false
    sessionStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  }

  function toggleUserInfo() {
    isUserInfoVisible.value = !isUserInfoVisible.value
  }

  function closeUserInfo() {
    isUserInfoVisible.value = false
  }

  function toggleAuthVisible() {
    isAuthVisible.value = !isAuthVisible.value
  }

  function closeAuthVisible() {
    isAuthVisible.value = false
  }

  return {
    isLoggedIn,
    userInfo,
    isUserInfoVisible,
    isAuthVisible,
    getIsLoggedIn,
    signin,
    signout,
    toggleUserInfo,
    closeUserInfo,
    toggleAuthVisible,
    closeAuthVisible,
    waitForAuth: () => authReady,
  }
})
