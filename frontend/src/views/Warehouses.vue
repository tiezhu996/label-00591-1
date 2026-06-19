<template>
  <div class="space-y-6 fade-in">
    <!-- 操作栏 -->
    <div class="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center">
      <h2 class="text-xl font-bold text-white">仓库管理</h2>
      <button @click="openDialog()" class="btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
        </svg>
        新增仓库
      </button>
    </div>
    
    <!-- 数据表格 -->
    <div class="glass rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="data-table">
          <thead>
            <tr>
              <th>仓库编号</th>
              <th>仓库名称</th>
              <th>位置</th>
              <th>负责人</th>
              <th>联系电话</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in list" :key="item.id">
              <td class="font-mono text-cyan-400">{{ item.code }}</td>
              <td>{{ item.name }}</td>
              <td>{{ item.location || '-' }}</td>
              <td>{{ item.manager || '-' }}</td>
              <td>{{ item.phone || '-' }}</td>
              <td>
                <span :class="item.is_active ? 'badge-success' : 'badge-danger'" class="badge">
                  {{ item.is_active ? '启用' : '禁用' }}
                </span>
              </td>
              <td>
                <div class="flex items-center gap-2">
                  <button @click="openDialog(item)" class="text-cyan-400 hover:text-cyan-300 transition-colors">
                    编辑
                  </button>
                  <button @click="handleDelete(item)" class="text-red-400 hover:text-red-300 transition-colors">
                    删除
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!list.length">
              <td colspan="7" class="text-center py-8 text-slate-500">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <!-- 分页 -->
      <div class="flex items-center justify-between p-4 border-t border-slate-700/50">
        <div class="text-sm text-slate-400">
          共 {{ total }} 条记录
        </div>
        <div class="flex items-center gap-2">
          <button 
            @click="page > 1 && (page--, loadData())"
            :disabled="page <= 1"
            class="btn-secondary px-3 py-1 text-sm disabled:opacity-50"
          >
            上一页
          </button>
          <span class="text-slate-400 text-sm">{{ page }} / {{ totalPages }}</span>
          <button 
            @click="page < totalPages && (page++, loadData())"
            :disabled="page >= totalPages"
            class="btn-secondary px-3 py-1 text-sm disabled:opacity-50"
          >
            下一页
          </button>
        </div>
      </div>
    </div>
    
    <!-- 弹窗 -->
    <Teleport to="body">
      <div v-if="showDialog" class="fixed inset-0 z-50 flex items-center justify-center p-4">
        <div class="absolute inset-0 bg-black/60" @click="showDialog = false"></div>
        <div class="relative w-full max-w-lg glass rounded-xl p-6 fade-in">
          <h3 class="text-lg font-bold text-white mb-4">{{ dialogTitle }}</h3>
          
          <form @submit.prevent="handleSubmit" class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm text-slate-300 mb-1">仓库编号 <span class="text-red-400">*</span></label>
                <input v-model="form.code" type="text" class="input-field" required :disabled="!!form.id" />
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">仓库名称 <span class="text-red-400">*</span></label>
                <input v-model="form.name" type="text" class="input-field" required />
              </div>
            </div>
            
            <div>
              <label class="block text-sm text-slate-300 mb-1">位置</label>
              <input v-model="form.location" type="text" class="input-field" />
            </div>
            
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm text-slate-300 mb-1">负责人</label>
                <input v-model="form.manager" type="text" class="input-field" />
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">联系电话</label>
                <input v-model="form.phone" type="text" class="input-field" />
              </div>
            </div>
            
            <div>
              <label class="block text-sm text-slate-300 mb-1">备注</label>
              <textarea v-model="form.description" class="input-field" rows="2"></textarea>
            </div>
            
            <div class="flex items-center gap-2">
              <input v-model="form.is_active" type="checkbox" id="is_active" class="w-4 h-4 rounded" />
              <label for="is_active" class="text-sm text-slate-300">启用</label>
            </div>
            
            <div class="flex justify-end gap-3 pt-4">
              <button type="button" @click="showDialog = false" class="btn-secondary">取消</button>
              <button type="submit" class="btn-primary" :disabled="loading">
                <span v-if="loading" class="loading-spinner mr-2"></span>
                {{ loading ? '保存中...' : '保存' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '@/api'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()

const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const loading = ref(false)
const showDialog = ref(false)

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const defaultForm = {
  id: null,
  code: '',
  name: '',
  location: '',
  manager: '',
  phone: '',
  description: '',
  is_active: true
}

const form = ref({ ...defaultForm })

const dialogTitle = computed(() => form.value.id ? '编辑仓库' : '新增仓库')

async function loadData() {
  try {
    const res = await api.warehouses.list({ page: page.value, page_size: pageSize.value })
    if (res.code === 200) {
      list.value = res.data.list
      total.value = res.data.total
    }
  } catch (error) {
    appStore.showError('加载数据失败')
  }
}

function openDialog(item = null) {
  if (item) {
    form.value = { ...item }
  } else {
    form.value = { ...defaultForm }
  }
  showDialog.value = true
}

async function handleSubmit() {
  loading.value = true
  try {
    if (form.value.id) {
      await api.warehouses.update(form.value.id, form.value)
      appStore.showSuccess('更新成功')
    } else {
      await api.warehouses.create(form.value)
      appStore.showSuccess('创建成功')
    }
    showDialog.value = false
    loadData()
  } catch (error) {
    appStore.showError(error.response?.data?.detail || '操作失败')
  } finally {
    loading.value = false
  }
}

async function handleDelete(item) {
  if (!confirm(`确定要删除仓库 "${item.name}" 吗？`)) return
  
  try {
    await api.warehouses.delete(item.id)
    appStore.showSuccess('删除成功')
    loadData()
  } catch (error) {
    appStore.showError(error.response?.data?.detail || '删除失败')
  }
}

onMounted(() => {
  loadData()
})
</script>
