<template>
  <div class="space-y-6 fade-in">
    <!-- 操作栏 -->
    <div class="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center">
      <h2 class="text-xl font-bold text-white">用户管理</h2>
      <button @click="openDialog()" class="btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
        </svg>
        新增用户
      </button>
    </div>
    
    <!-- 数据表格 -->
    <div class="glass rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="data-table">
          <thead>
            <tr>
              <th>用户名</th>
              <th>真实姓名</th>
              <th>角色</th>
              <th>状态</th>
              <th>创建时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in list" :key="item.id">
              <td class="font-mono text-cyan-400">{{ item.username }}</td>
              <td>{{ item.real_name || '-' }}</td>
              <td>
                <span :class="item.role === 'admin' ? 'badge-info' : 'badge-success'" class="badge">
                  {{ item.role === 'admin' ? '管理员' : '普通用户' }}
                </span>
              </td>
              <td>
                <span :class="item.is_active ? 'badge-success' : 'badge-danger'" class="badge">
                  {{ item.is_active ? '启用' : '禁用' }}
                </span>
              </td>
              <td class="text-slate-400 text-sm">{{ formatDateTime(item.created_at) }}</td>
              <td>
                <div class="flex items-center gap-2">
                  <button @click="openDialog(item)" class="text-cyan-400 hover:text-cyan-300 transition-colors">编辑</button>
                  <button 
                    v-if="item.username !== 'admin'" 
                    @click="handleDelete(item)" 
                    class="text-red-400 hover:text-red-300 transition-colors"
                  >
                    删除
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!list.length">
              <td colspan="6" class="text-center py-8 text-slate-500">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <!-- 分页 -->
      <div class="flex items-center justify-between p-4 border-t border-slate-700/50">
        <div class="text-sm text-slate-400">共 {{ total }} 条记录</div>
        <div class="flex items-center gap-2">
          <button @click="page > 1 && (page--, loadData())" :disabled="page <= 1" class="btn-secondary px-3 py-1 text-sm disabled:opacity-50">上一页</button>
          <span class="text-slate-400 text-sm">{{ page }} / {{ totalPages }}</span>
          <button @click="page < totalPages && (page++, loadData())" :disabled="page >= totalPages" class="btn-secondary px-3 py-1 text-sm disabled:opacity-50">下一页</button>
        </div>
      </div>
    </div>
    
    <!-- 弹窗 -->
    <Teleport to="body">
      <div v-if="showDialog" class="fixed inset-0 z-50 flex items-center justify-center p-4">
        <div class="absolute inset-0 bg-black/60" @click="showDialog = false"></div>
        <div class="relative w-full max-w-md glass rounded-xl p-6 fade-in">
          <h3 class="text-lg font-bold text-white mb-4">{{ dialogTitle }}</h3>
          
          <form @submit.prevent="handleSubmit" class="space-y-4">
            <div>
              <label class="block text-sm text-slate-300 mb-1">用户名 <span class="text-red-400">*</span></label>
              <input v-model="form.username" type="text" class="input-field" required :disabled="!!form.id" />
            </div>
            <div>
              <label class="block text-sm text-slate-300 mb-1">
                密码 
                <span v-if="!form.id" class="text-red-400">*</span>
                <span v-else class="text-slate-500 text-xs">(留空则不修改)</span>
              </label>
              <input v-model="form.password" type="password" class="input-field" :required="!form.id" />
            </div>
            <div>
              <label class="block text-sm text-slate-300 mb-1">真实姓名</label>
              <input v-model="form.real_name" type="text" class="input-field" />
            </div>
            <div>
              <label class="block text-sm text-slate-300 mb-1">角色</label>
              <select v-model="form.role" class="input-field">
                <option value="user">普通用户</option>
                <option value="admin">管理员</option>
              </select>
            </div>
            <div class="flex items-center gap-2">
              <input v-model="form.is_active" type="checkbox" id="is_active" class="w-4 h-4 rounded" />
              <label for="is_active" class="text-sm text-slate-300">启用</label>
            </div>
            
            <div class="flex justify-end gap-3 pt-4">
              <button type="button" @click="showDialog = false" class="btn-secondary">取消</button>
              <button type="submit" class="btn-primary" :disabled="loading">{{ loading ? '保存中...' : '保存' }}</button>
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

const defaultForm = { id: null, username: '', password: '', real_name: '', role: 'user', is_active: true }
const form = ref({ ...defaultForm })
const dialogTitle = computed(() => form.value.id ? '编辑用户' : '新增用户')

function formatDateTime(date) {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

async function loadData() {
  try {
    const res = await api.users.list({ page: page.value, page_size: pageSize.value })
    if (res.code === 200) { list.value = res.data.list; total.value = res.data.total }
  } catch (error) { appStore.showError('加载数据失败') }
}

function openDialog(item = null) {
  if (item) {
    form.value = { ...item, password: '' }
  } else {
    form.value = { ...defaultForm }
  }
  showDialog.value = true
}

async function handleSubmit() {
  loading.value = true
  try {
    const data = { ...form.value }
    if (form.value.id && !data.password) {
      delete data.password
    }
    
    if (form.value.id) {
      await api.users.update(form.value.id, data)
      appStore.showSuccess('更新成功')
    } else {
      await api.users.create(data)
      appStore.showSuccess('创建成功')
    }
    showDialog.value = false
    loadData()
  } catch (error) { appStore.showError(error.response?.data?.detail || '操作失败') }
  finally { loading.value = false }
}

async function handleDelete(item) {
  if (!confirm(`确定要删除用户 "${item.username}" 吗？`)) return
  try {
    await api.users.delete(item.id)
    appStore.showSuccess('删除成功')
    loadData()
  } catch (error) { appStore.showError(error.response?.data?.detail || '删除失败') }
}

onMounted(() => { loadData() })
</script>
