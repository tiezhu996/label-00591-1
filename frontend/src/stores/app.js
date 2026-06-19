import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  const loading = ref(false)
  const sidebarCollapsed = ref(false)
  const toast = ref({
    show: false,
    message: '',
    type: 'info' // success, error, warning, info
  })
  
  function setLoading(value) {
    loading.value = value
  }
  
  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }
  
  function showToast(message, type = 'info', duration = 3000) {
    toast.value = { show: true, message, type }
    setTimeout(() => {
      toast.value.show = false
    }, duration)
  }
  
  function showSuccess(message) {
    showToast(message, 'success')
  }
  
  function showError(message) {
    showToast(message, 'error')
  }
  
  function showWarning(message) {
    showToast(message, 'warning')
  }
  
  return {
    loading,
    sidebarCollapsed,
    toast,
    setLoading,
    toggleSidebar,
    showToast,
    showSuccess,
    showError,
    showWarning
  }
})
