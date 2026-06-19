<template>
  <div class="space-y-6 fade-in">
    <!-- 操作栏 -->
    <div class="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center">
      <h2 class="text-xl font-bold text-white">物料管理</h2>
      <button @click="openDialog()" class="btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
        </svg>
        新增物料
      </button>
    </div>
    
    <!-- 搜索栏 -->
    <div class="glass rounded-xl p-4">
      <div class="flex items-center gap-3">
        <input v-model="search.code" type="text" class="input-field !w-44 flex-shrink-0" placeholder="物料编号" />
        <input v-model="search.name" type="text" class="input-field !w-44 flex-shrink-0" placeholder="物料名称" />
        <input v-model="search.specification" type="text" class="input-field !w-44 flex-shrink-0" placeholder="规格型号" />
        <button @click="loadData()" class="btn-primary px-5 py-2.5 flex-shrink-0">查询</button>
        <button @click="resetSearch()" class="btn-secondary px-5 py-2.5 flex-shrink-0">重置</button>
      </div>
    </div>
    
    <!-- 数据表格 -->
    <div class="glass rounded-xl overflow-hidden">
      <div class="overflow-x-auto">
        <table class="data-table">
          <thead>
            <tr>
              <th>物料编号</th>
              <th>物料名称</th>
              <th>规格型号</th>
              <th>分类</th>
              <th>单位</th>
              <th>单价</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in list" :key="item.id">
              <td class="font-mono text-cyan-400">{{ item.code }}</td>
              <td>{{ item.name }}</td>
              <td>{{ item.specification || '-' }}</td>
              <td>{{ item.category_name || '-' }}</td>
              <td>{{ item.unit_name || '-' }}</td>
              <td class="text-emerald-400">¥{{ item.unit_price }}</td>
              <td>
                <span :class="item.is_active ? 'badge-success' : 'badge-danger'" class="badge">
                  {{ item.is_active ? '启用' : '禁用' }}
                </span>
              </td>
              <td>
                <div class="flex items-center gap-2">
                  <button @click="openDialog(item)" class="text-cyan-400 hover:text-cyan-300 transition-colors">编辑</button>
                  <button @click="handleDelete(item)" class="text-red-400 hover:text-red-300 transition-colors">删除</button>
                </div>
              </td>
            </tr>
            <tr v-if="!list.length">
              <td colspan="8" class="text-center py-8 text-slate-500">暂无数据</td>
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
        <div class="relative w-full max-w-lg glass rounded-xl p-6 fade-in">
          <h3 class="text-lg font-bold text-white mb-4">{{ dialogTitle }}</h3>
          
          <form @submit.prevent="handleSubmit" class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm text-slate-300 mb-1">物料编号 <span class="text-red-400">*</span></label>
                <input v-model="form.code" type="text" class="input-field" required :disabled="!!form.id" />
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">物料名称 <span class="text-red-400">*</span></label>
                <input v-model="form.name" type="text" class="input-field" required />
              </div>
            </div>
            
            <div>
              <label class="block text-sm text-slate-300 mb-1">规格型号</label>
              <input v-model="form.specification" type="text" class="input-field" />
            </div>
            
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm text-slate-300 mb-1">物料分类</label>
                <select v-model="form.category_id" class="input-field">
                  <option :value="null">请选择</option>
                  <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
                </select>
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">计量单位</label>
                <select v-model="form.unit_id" class="input-field">
                  <option :value="null">请选择</option>
                  <option v-for="u in units" :key="u.id" :value="u.id">{{ u.name }}</option>
                </select>
              </div>
            </div>
            
            <div class="grid grid-cols-3 gap-4">
              <div>
                <label class="block text-sm text-slate-300 mb-1">单价</label>
                <input v-model.number="form.unit_price" type="number" step="0.01" min="0" class="input-field" />
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">最低库存</label>
                <input v-model.number="form.min_stock" type="number" min="0" class="input-field" />
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">最高库存</label>
                <input v-model.number="form.max_stock" type="number" min="0" class="input-field" />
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
              <button type="submit" class="btn-primary" :disabled="loading">{{ loading ? '保存中...' : '保存' }}</button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import api from '@/api'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const loading = ref(false)
const showDialog = ref(false)
const categories = ref([])
const units = ref([])

const search = reactive({ code: '', name: '', specification: '' })

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const defaultForm = { id: null, code: '', name: '', specification: '', category_id: null, unit_id: null, unit_price: 0, min_stock: 0, max_stock: 0, description: '', is_active: true }
const form = ref({ ...defaultForm })
const dialogTitle = computed(() => form.value.id ? '编辑物料' : '新增物料')

async function loadData() {
  try {
    const res = await api.materials.list({ page: page.value, page_size: pageSize.value, ...search })
    if (res.code === 200) { list.value = res.data.list; total.value = res.data.total }
  } catch (error) { appStore.showError('加载数据失败') }
}

async function loadOptions() {
  try {
    const [catRes, unitRes] = await Promise.all([api.categories.all(), api.units.all()])
    if (catRes.code === 200) categories.value = catRes.data
    if (unitRes.code === 200) units.value = unitRes.data
  } catch (error) { console.error('加载选项失败:', error) }
}

function resetSearch() {
  Object.assign(search, { code: '', name: '', specification: '' })
  page.value = 1
  loadData()
}

function openDialog(item = null) {
  form.value = item ? { ...item } : { ...defaultForm }
  showDialog.value = true
}

async function handleSubmit() {
  loading.value = true
  try {
    if (form.value.id) {
      await api.materials.update(form.value.id, form.value)
      appStore.showSuccess('更新成功')
    } else {
      await api.materials.create(form.value)
      appStore.showSuccess('创建成功')
    }
    showDialog.value = false
    loadData()
  } catch (error) { appStore.showError(error.response?.data?.detail || '操作失败') }
  finally { loading.value = false }
}

async function handleDelete(item) {
  if (!confirm(`确定要删除物料 "${item.name}" 吗？`)) return
  try {
    await api.materials.delete(item.id)
    appStore.showSuccess('删除成功')
    loadData()
  } catch (error) { appStore.showError(error.response?.data?.detail || '删除失败') }
}

onMounted(() => { loadData(); loadOptions() })
</script>
