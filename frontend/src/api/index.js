import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import router from '@/router'

// 创建 axios 实例
const http = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
http.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
http.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore()
      authStore.logout()
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

// API 模块
const api = {
  // 认证
  auth: {
    login: (username, password) => {
      const formData = new URLSearchParams()
      formData.append('username', username)
      formData.append('password', password)
      return http.post('/auth/login', formData, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
      })
    },
    getMe: () => http.get('/auth/me')
  },
  
  // 用户管理
  users: {
    list: (params) => http.get('/users', { params }),
    get: (id) => http.get(`/users/${id}`),
    create: (data) => http.post('/users', data),
    update: (id, data) => http.put(`/users/${id}`, data),
    delete: (id) => http.delete(`/users/${id}`)
  },
  
  // 仓库管理
  warehouses: {
    list: (params) => http.get('/warehouses', { params }),
    all: () => http.get('/warehouses/all'),
    get: (id) => http.get(`/warehouses/${id}`),
    create: (data) => http.post('/warehouses', data),
    update: (id, data) => http.put(`/warehouses/${id}`, data),
    delete: (id) => http.delete(`/warehouses/${id}`)
  },
  
  // 物料分类
  categories: {
    list: (params) => http.get('/categories', { params }),
    all: () => http.get('/categories/all'),
    get: (id) => http.get(`/categories/${id}`),
    create: (data) => http.post('/categories', data),
    update: (id, data) => http.put(`/categories/${id}`, data),
    delete: (id) => http.delete(`/categories/${id}`)
  },
  
  // 计量单位
  units: {
    list: (params) => http.get('/units', { params }),
    all: () => http.get('/units/all'),
    get: (id) => http.get(`/units/${id}`),
    create: (data) => http.post('/units', data),
    update: (id, data) => http.put(`/units/${id}`, data),
    delete: (id) => http.delete(`/units/${id}`)
  },
  
  // 物料管理
  materials: {
    list: (params) => http.get('/materials', { params }),
    all: () => http.get('/materials/all'),
    get: (id) => http.get(`/materials/${id}`),
    create: (data) => http.post('/materials', data),
    update: (id, data) => http.put(`/materials/${id}`, data),
    delete: (id) => http.delete(`/materials/${id}`)
  },
  
  // 库存管理
  stocks: {
    list: (params) => http.get('/stocks', { params }),
    lowStock: () => http.get('/stocks/low-stock'),
    totalValue: () => http.get('/stocks/total-value')
  },
  
  // 入库管理
  stockIn: {
    list: (params) => http.get('/stock-in', { params }),
    get: (id) => http.get(`/stock-in/${id}`),
    create: (data) => http.post('/stock-in', data)
  },
  
  // 出库管理
  stockOut: {
    list: (params) => http.get('/stock-out', { params }),
    get: (id) => http.get(`/stock-out/${id}`),
    create: (data) => http.post('/stock-out', data)
  },
  
  // 报表
  reports: {
    dashboard: () => http.get('/reports/dashboard'),
    monthly: (params) => http.get('/reports/monthly', { params })
  }
}

export default api
