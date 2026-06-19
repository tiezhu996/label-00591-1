<template>
  <div class="space-y-6 fade-in">
    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="stat-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-400">仓库总数</p>
            <p class="text-3xl font-bold text-white mt-1">{{ stats.total_warehouses }}</p>
          </div>
          <div class="w-12 h-12 rounded-lg bg-cyan-500/20 flex items-center justify-center">
            <svg class="w-6 h-6 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"/>
            </svg>
          </div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-400">物料种类</p>
            <p class="text-3xl font-bold text-white mt-1">{{ stats.total_materials }}</p>
          </div>
          <div class="w-12 h-12 rounded-lg bg-blue-500/20 flex items-center justify-center">
            <svg class="w-6 h-6 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/>
            </svg>
          </div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-400">库存总价值</p>
            <p class="text-3xl font-bold text-white mt-1">¥{{ formatNumber(stats.total_stock_value) }}</p>
          </div>
          <div class="w-12 h-12 rounded-lg bg-emerald-500/20 flex items-center justify-center">
            <svg class="w-6 h-6 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
          </div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-400">库存预警</p>
            <p class="text-3xl font-bold mt-1" :class="stats.low_stock_count > 0 ? 'text-amber-400' : 'text-white'">
              {{ stats.low_stock_count }}
            </p>
          </div>
          <div class="w-12 h-12 rounded-lg" :class="stats.low_stock_count > 0 ? 'bg-amber-500/20' : 'bg-slate-500/20'">
            <div class="w-full h-full flex items-center justify-center">
              <svg class="w-6 h-6" :class="stats.low_stock_count > 0 ? 'text-amber-400' : 'text-slate-400'" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
              </svg>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 今日统计 -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div class="stat-card">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 rounded-lg bg-cyan-500/20 flex items-center justify-center">
            <svg class="w-5 h-5 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 10l7-7m0 0l7 7m-7-7v18"/>
            </svg>
          </div>
          <div>
            <p class="text-sm text-slate-400">今日入库</p>
            <p class="text-xl font-bold text-white">{{ stats.today_stock_in }} 单</p>
          </div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
            <svg class="w-5 h-5 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 14l-7 7m0 0l-7-7m7 7V3"/>
            </svg>
          </div>
          <div>
            <p class="text-sm text-slate-400">今日出库</p>
            <p class="text-xl font-bold text-white">{{ stats.today_stock_out }} 单</p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 最近记录 -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- 最近入库 -->
      <div class="glass rounded-xl p-5">
        <h3 class="text-lg font-medium text-white mb-4 flex items-center gap-2">
          <svg class="w-5 h-5 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 10l7-7m0 0l7 7m-7-7v18"/>
          </svg>
          最近入库
        </h3>
        <div class="space-y-3">
          <div 
            v-for="item in stats.recent_stock_in" 
            :key="item.id"
            class="flex items-center justify-between p-3 rounded-lg bg-slate-800/30 hover:bg-slate-800/50 transition-colors"
          >
            <div>
              <p class="text-white font-medium">{{ item.record_no }}</p>
              <p class="text-sm text-slate-400">{{ item.warehouse_name }}</p>
            </div>
            <div class="text-right">
              <p class="text-cyan-400 font-medium">+{{ item.total_quantity }}</p>
              <p class="text-sm text-slate-400">¥{{ item.total_amount }}</p>
            </div>
          </div>
          <div v-if="!stats.recent_stock_in?.length" class="text-center py-8 text-slate-500">
            暂无入库记录
          </div>
        </div>
      </div>
      
      <!-- 最近出库 -->
      <div class="glass rounded-xl p-5">
        <h3 class="text-lg font-medium text-white mb-4 flex items-center gap-2">
          <svg class="w-5 h-5 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 14l-7 7m0 0l-7-7m7 7V3"/>
          </svg>
          最近出库
        </h3>
        <div class="space-y-3">
          <div 
            v-for="item in stats.recent_stock_out" 
            :key="item.id"
            class="flex items-center justify-between p-3 rounded-lg bg-slate-800/30 hover:bg-slate-800/50 transition-colors"
          >
            <div>
              <p class="text-white font-medium">{{ item.record_no }}</p>
              <p class="text-sm text-slate-400">{{ item.warehouse_name }}</p>
            </div>
            <div class="text-right">
              <p class="text-blue-400 font-medium">-{{ item.total_quantity }}</p>
              <p class="text-sm text-slate-400">¥{{ item.total_amount }}</p>
            </div>
          </div>
          <div v-if="!stats.recent_stock_out?.length" class="text-center py-8 text-slate-500">
            暂无出库记录
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()

const stats = ref({
  total_warehouses: 0,
  total_materials: 0,
  total_stock_value: 0,
  today_stock_in: 0,
  today_stock_out: 0,
  low_stock_count: 0,
  recent_stock_in: [],
  recent_stock_out: []
})

function formatNumber(num) {
  if (!num) return '0'
  return Number(num).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

async function loadDashboard() {
  try {
    const res = await api.reports.dashboard()
    if (res.code === 200) {
      stats.value = res.data
    }
  } catch (error) {
    appStore.showError('加载统计数据失败')
  }
}

onMounted(() => {
  loadDashboard()
})
</script>
