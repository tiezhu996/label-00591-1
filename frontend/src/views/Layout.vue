<template>
  <div class="min-h-screen flex">
    <!-- 侧边栏 -->
    <aside 
      class="fixed left-0 top-0 h-full z-40 transition-all duration-300"
      :class="appStore.sidebarCollapsed ? 'w-16' : 'w-64'"
    >
      <div class="h-full glass-dark flex flex-col">
        <!-- Logo -->
        <div class="h-16 flex items-center justify-center border-b border-slate-700/50">
          <div class="flex items-center gap-3">
            <div class="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
              <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/>
              </svg>
            </div>
            <span v-if="!appStore.sidebarCollapsed" class="text-lg font-bold text-white">仓储管理</span>
          </div>
        </div>
        
        <!-- 菜单 -->
        <nav class="flex-1 overflow-y-auto py-4 px-2">
          <div v-for="group in menuGroups" :key="group.title" class="mb-4">
            <div v-if="!appStore.sidebarCollapsed" class="px-3 mb-2 text-xs text-slate-500 uppercase tracking-wider">
              {{ group.title }}
            </div>
            <div class="space-y-1">
              <router-link
                v-for="item in group.items"
                :key="item.path"
                :to="item.path"
                v-show="!item.adminOnly || authStore.isAdmin"
                class="menu-item"
                :class="{ 'active': $route.path === item.path }"
              >
                <component :is="item.icon" class="w-5 h-5 flex-shrink-0" />
                <span v-if="!appStore.sidebarCollapsed">{{ item.name }}</span>
              </router-link>
            </div>
          </div>
        </nav>
        
        <!-- 底部 -->
        <div class="p-4 border-t border-slate-700/50">
          <button 
            @click="appStore.toggleSidebar"
            class="w-full flex items-center justify-center gap-2 py-2 text-slate-400 hover:text-white transition-colors"
          >
            <svg 
              class="w-5 h-5 transition-transform duration-300"
              :class="{ 'rotate-180': appStore.sidebarCollapsed }"
              fill="none" stroke="currentColor" viewBox="0 0 24 24"
            >
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 19l-7-7 7-7m8 14l-7-7 7-7"/>
            </svg>
            <span v-if="!appStore.sidebarCollapsed">收起菜单</span>
          </button>
        </div>
      </div>
    </aside>
    
    <!-- 主内容区 -->
    <main 
      class="flex-1 transition-all duration-300"
      :class="appStore.sidebarCollapsed ? 'ml-16' : 'ml-64'"
    >
      <!-- 顶部导航 -->
      <header class="h-16 glass-dark sticky top-0 z-30 flex items-center justify-between px-6 border-b border-slate-700/50">
        <div class="flex items-center gap-4">
          <h2 class="text-lg font-medium text-white">{{ currentTitle }}</h2>
        </div>
        
        <div class="flex items-center gap-4">
          <!-- 用户信息 -->
          <div class="flex items-center gap-3">
            <div class="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center text-white text-sm font-medium">
              {{ userInitial }}
            </div>
            <div v-if="authStore.user" class="hidden sm:block">
              <div class="text-sm text-white">{{ authStore.user.real_name || authStore.user.username }}</div>
              <div class="text-xs text-slate-400">{{ authStore.user.role === 'admin' ? '管理员' : '普通用户' }}</div>
            </div>
          </div>
          
          <!-- 退出按钮 -->
          <button 
            @click="handleLogout"
            class="p-2 text-slate-400 hover:text-red-400 transition-colors"
            title="退出登录"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"/>
            </svg>
          </button>
        </div>
      </header>
      
      <!-- 页面内容 -->
      <div class="p-6">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </main>
    
    <!-- Toast 提示 -->
    <Transition name="toast">
      <div 
        v-if="appStore.toast.show"
        class="fixed top-20 right-6 z-50 px-4 py-3 rounded-lg shadow-lg flex items-center gap-3"
        :class="{
          'bg-emerald-500/90 text-white': appStore.toast.type === 'success',
          'bg-red-500/90 text-white': appStore.toast.type === 'error',
          'bg-amber-500/90 text-white': appStore.toast.type === 'warning',
          'bg-cyan-500/90 text-white': appStore.toast.type === 'info'
        }"
      >
        <svg v-if="appStore.toast.type === 'success'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
        </svg>
        <svg v-else-if="appStore.toast.type === 'error'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
        </svg>
        <span>{{ appStore.toast.message }}</span>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { computed, h } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const appStore = useAppStore()

const currentTitle = computed(() => route.meta.title || '仓储管理系统')

const userInitial = computed(() => {
  const name = authStore.user?.real_name || authStore.user?.username || ''
  return name.charAt(0).toUpperCase()
})

// 图标组件
const IconHome = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6' })])}
const IconWarehouse = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4' })])}
const IconCategory = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z' })])}
const IconUnit = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l-3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3' })])}
const IconMaterial = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4' })])}
const IconStockIn = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M5 10l7-7m0 0l7 7m-7-7v18' })])}
const IconStockOut = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M19 14l-7 7m0 0l-7-7m7 7V3' })])}
const IconStock = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01' })])}
const IconReport = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z' })])}
const IconUser = { render: () => h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2', d: 'M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z' })])}

const menuGroups = [
  {
    title: '首页',
    items: [
      { name: '系统首页', path: '/', icon: IconHome }
    ]
  },
  {
    title: '基础数据',
    items: [
      { name: '仓库管理', path: '/warehouses', icon: IconWarehouse },
      { name: '物料分类', path: '/categories', icon: IconCategory },
      { name: '计量单位', path: '/units', icon: IconUnit },
      { name: '物料管理', path: '/materials', icon: IconMaterial }
    ]
  },
  {
    title: '库存管理',
    items: [
      { name: '入库管理', path: '/stock-in', icon: IconStockIn },
      { name: '出库管理', path: '/stock-out', icon: IconStockOut },
      { name: '库存查询', path: '/stocks', icon: IconStock }
    ]
  },
  {
    title: '统计分析',
    items: [
      { name: '统计报表', path: '/reports', icon: IconReport }
    ]
  },
  {
    title: '系统管理',
    items: [
      { name: '用户管理', path: '/users', icon: IconUser, adminOnly: true }
    ]
  }
]

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.toast-enter-active {
  animation: slideIn 0.3s ease-out;
}

.toast-leave-active {
  animation: slideOut 0.3s ease-in;
}

@keyframes slideIn {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

@keyframes slideOut {
  from {
    transform: translateX(0);
    opacity: 1;
  }
  to {
    transform: translateX(100%);
    opacity: 0;
  }
}
</style>
