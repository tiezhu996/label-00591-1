import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  
  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  
  async function login(username, password) {
    try {
      const response = await api.auth.login(username, password)
      if (response.access_token) {
        token.value = response.access_token
        localStorage.setItem('token', response.access_token)
        
        // 获取用户信息
        await fetchUserInfo()
        return { success: true }
      }
      return { success: false, message: '登录失败' }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.detail || error.message || '登录失败' 
      }
    }
  }
  
  async function fetchUserInfo() {
    try {
      const response = await api.auth.getMe()
      user.value = response
      localStorage.setItem('user', JSON.stringify(response))
    } catch (error) {
      console.error('获取用户信息失败:', error)
    }
  }
  
  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }
  
  return {
    token,
    user,
    isAuthenticated,
    isAdmin,
    login,
    logout,
    fetchUserInfo
  }
})
