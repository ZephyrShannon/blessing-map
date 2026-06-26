import { defineStore } from 'pinia'
import { ref } from 'vue'
import { authApi, userApi } from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const isLoading = ref(false)

  const checkLogin = async () => {
    try {
      const res = await authApi.getCurrentUser()
      user.value = res.data
    } catch {
      user.value = null
    }
  }

  const register = async (data) => {
    isLoading.value = true
    try {
      const res = await authApi.register(data)
      return res.data
    } finally {
      isLoading.value = false
    }
  }

  const emailLogin = async (data) => {
    isLoading.value = true
    try {
      const res = await authApi.login(data)
      await checkLogin()
      return res.data
    } finally {
      isLoading.value = false
    }
  }

  const wechatLogin = async () => {
    const res = await authApi.getWechatUrl()
    return res.data.url
  }

  const logout = async () => {
    await authApi.logout()
    user.value = null
  }

  const updateUser = async (data) => {
    isLoading.value = true
    try {
      const res = await userApi.updateUser(data)
      user.value = res.data
      return res.data
    } finally {
      isLoading.value = false
    }
  }

  return {
    user,
    isLoading,
    checkLogin,
    register,
    emailLogin,
    wechatLogin,
    logout,
    updateUser
  }
})
