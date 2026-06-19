<template>
  <div class="space-y-6 fade-in">
    <!-- 操作栏 -->
    <div class="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center">
      <h2 class="text-xl font-bold text-white">入库管理</h2>
      <button @click="openCreateDialog()" class="btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
        </svg>
        新增入库
      </button>
    </div>
    
    <!-- 搜索栏 -->
    <div class="glass rounded-xl p-4">
      <div class="flex items-center gap-3">
        <select v-model="search.warehouse_id" class="input-field !w-40 flex-shrink-0">
          <option :value="null">全部仓库</option>
          <option v-for="w in warehouses" :key="w.id" :value="w.id">{{ w.name }}</option>
        </select>
        <input v-model="search.material_code" type="text" class="input-field !w-40 flex-shrink-0" placeholder="物料编号" />
        <input v-model="search.material_name" type="text" class="input-field !w-40 flex-shrink-0" placeholder="物料名称" />
        <input v-model="search.start_date" type="date" class="input-field !w-44 flex-shrink-0" />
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
              <th>入库单号</th>
              <th>仓库</th>
              <th>供应商</th>
              <th>经办人</th>
              <th>总数量</th>
              <th>总金额</th>
              <th>入库日期</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in list" :key="item.id">
              <td class="font-mono text-cyan-400">{{ item.record_no }}</td>
              <td>{{ item.warehouse_name }}</td>
              <td>{{ item.supplier || '-' }}</td>
              <td>{{ item.operator || '-' }}</td>
              <td class="text-emerald-400">+{{ item.total_quantity }}</td>
              <td class="text-emerald-400">¥{{ item.total_amount }}</td>
              <td>{{ formatDate(item.record_date) }}</td>
              <td>
                <button @click="viewDetail(item)" class="text-cyan-400 hover:text-cyan-300 transition-colors">查看明细</button>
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
    
    <!-- 新增入库弹窗 -->
    <Teleport to="body">
      <div v-if="showCreateDialog" class="fixed inset-0 z-50 flex items-center justify-center p-4">
        <div class="absolute inset-0 bg-black/60" @click="showCreateDialog = false"></div>
        <div class="relative w-full max-w-4xl glass rounded-xl p-6 fade-in max-h-[90vh] overflow-y-auto">
          <h3 class="text-lg font-bold text-white mb-4">新增入库单</h3>
          
          <form @submit.prevent="handleCreate" class="space-y-4">
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label class="block text-sm text-slate-300 mb-1">仓库 <span class="text-red-400">*</span></label>
                <select v-model="createForm.warehouse_id" class="input-field" required>
                  <option :value="null" disabled>请选择仓库</option>
                  <option v-for="w in warehouses" :key="w.id" :value="w.id">{{ w.name }}</option>
                </select>
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">供应商</label>
                <input v-model="createForm.supplier" type="text" class="input-field" />
              </div>
              <div>
                <label class="block text-sm text-slate-300 mb-1">经办人</label>
                <input v-model="createForm.operator" type="text" class="input-field" />
              </div>
            </div>
            
            <div>
              <label class="block text-sm text-slate-300 mb-1">备注</label>
              <input v-model="createForm.remark" type="text" class="input-field" />
            </div>
            
            <!-- 入库明细 -->
            <div>
              <div class="flex items-center justify-between mb-2">
                <label class="text-sm text-slate-300">入库明细 <span class="text-red-400">*</span></label>
                <button type="button" @click="addItem()" class="text-sm text-cyan-400 hover:text-cyan-300">+ 添加物料</button>
              </div>
              <div class="space-y-2">
                <div v-for="(item, index) in createForm.items" :key="index" class="grid grid-cols-12 gap-2 items-end bg-slate-800/30 p-3 rounded-lg">
                  <div class="col-span-4">
                    <label v-if="index === 0" class="block text-xs text-slate-400 mb-1">物料</label>
                    <select v-model="item.material_id" class="input-field text-sm" required @change="onMaterialChange(item)">
                      <option :value="null" disabled>选择物料</option>
                      <option v-for="m in materials" :key="m.id" :value="m.id">{{ m.code }} - {{ m.name }}</option>
                    </select>
                  </div>
                  <div class="col-span-2">
                    <label v-if="index === 0" class="block text-xs text-slate-400 mb-1">数量</label>
                    <input v-model.number="item.quantity" type="number" min="1" class="input-field text-sm" required />
                  </div>
                  <div class="col-span-2">
                    <label v-if="index === 0" class="block text-xs text-slate-400 mb-1">单价</label>
                    <input v-model.number="item.unit_price" type="number" step="0.01" min="0" class="input-field text-sm" required />
                  </div>
                  <div class="col-span-2">
                    <label v-if="index === 0" class="block text-xs text-slate-400 mb-1">金额</label>
                    <div class="input-field text-sm bg-slate-900/50">¥{{ (item.quantity * item.unit_price).toFixed(2) }}</div>
                  </div>
                  <div class="col-span-2">
                    <button v-if="createForm.items.length > 1" type="button" @click="removeItem(index)" class="btn-danger text-sm w-full">删除</button>
                  </div>
                </div>
              </div>
              <div class="mt-3 text-right text-white">
                合计：<span class="text-xl font-bold text-emerald-400">¥{{ totalAmount.toFixed(2) }}</span>
              </div>
            </div>
            
            <div class="flex justify-end gap-3 pt-4">
              <button type="button" @click="showCreateDialog = false" class="btn-secondary">取消</button>
              <button type="submit" class="btn-primary" :disabled="loading">{{ loading ? '提交中...' : '提交入库' }}</button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
    
    <!-- 查看明细弹窗 -->
    <Teleport to="body">
      <div v-if="showDetailDialog" class="fixed inset-0 z-50 flex items-center justify-center p-4">
        <div class="absolute inset-0 bg-black/60" @click="showDetailDialog = false"></div>
        <div class="relative w-full max-w-3xl glass rounded-xl p-6 fade-in">
          <h3 class="text-lg font-bold text-white mb-4">入库单详情 - {{ detailData?.record_no }}</h3>
          
          <div class="grid grid-cols-2 gap-4 mb-4 text-sm">
            <div><span class="text-slate-400">仓库：</span><span class="text-white">{{ detailData?.warehouse_name }}</span></div>
            <div><span class="text-slate-400">供应商：</span><span class="text-white">{{ detailData?.supplier || '-' }}</span></div>
            <div><span class="text-slate-400">经办人：</span><span class="text-white">{{ detailData?.operator || '-' }}</span></div>
            <div><span class="text-slate-400">入库日期：</span><span class="text-white">{{ formatDate(detailData?.record_date) }}</span></div>
          </div>
          
          <table class="data-table">
            <thead>
              <tr>
                <th>物料编号</th>
                <th>物料名称</th>
                <th>规格</th>
                <th>单位</th>
                <th>数量</th>
                <th>单价</th>
                <th>金额</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in detailData?.items" :key="item.id">
                <td class="font-mono text-cyan-400">{{ item.material_code }}</td>
                <td>{{ item.material_name }}</td>
                <td>{{ item.material_spec || '-' }}</td>
                <td>{{ item.unit_name || '-' }}</td>
                <td>{{ item.quantity }}</td>
                <td>¥{{ item.unit_price }}</td>
                <td class="text-emerald-400">¥{{ item.amount }}</td>
              </tr>
            </tbody>
            <tfoot>
              <tr class="border-t border-slate-600">
                <td colspan="4" class="text-right font-medium">合计</td>
                <td class="text-emerald-400 font-bold">{{ detailData?.total_quantity }}</td>
                <td></td>
                <td class="text-emerald-400 font-bold">¥{{ detailData?.total_amount }}</td>
              </tr>
            </tfoot>
          </table>
          
          <div class="flex justify-end pt-4">
            <button @click="showDetailDialog = false" class="btn-secondary">关闭</button>
          </div>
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
const warehouses = ref([])
const materials = ref([])

const showCreateDialog = ref(false)
const showDetailDialog = ref(false)
const detailData = ref(null)

const search = reactive({ warehouse_id: null, material_code: '', material_name: '', start_date: '' })

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

const defaultItem = { material_id: null, quantity: 1, unit_price: 0, remark: '' }
const createForm = reactive({
  warehouse_id: null,
  supplier: '',
  operator: '',
  remark: '',
  items: [{ ...defaultItem }]
})

const totalAmount = computed(() => {
  return createForm.items.reduce((sum, item) => sum + (item.quantity * item.unit_price), 0)
})

function formatDate(date) {
  if (!date) return '-'
  return new Date(date).toLocaleDateString('zh-CN')
}

async function loadData() {
  try {
    const res = await api.stockIn.list({ page: page.value, page_size: pageSize.value, ...search })
    if (res.code === 200) { list.value = res.data.list; total.value = res.data.total }
  } catch (error) { appStore.showError('加载数据失败') }
}

async function loadOptions() {
  try {
    const [whRes, matRes] = await Promise.all([api.warehouses.all(), api.materials.all()])
    if (whRes.code === 200) warehouses.value = whRes.data
    if (matRes.code === 200) materials.value = matRes.data
  } catch (error) { console.error('加载选项失败:', error) }
}

function resetSearch() {
  Object.assign(search, { warehouse_id: null, material_code: '', material_name: '', start_date: '' })
  page.value = 1
  loadData()
}

function openCreateDialog() {
  Object.assign(createForm, { warehouse_id: null, supplier: '', operator: '', remark: '', items: [{ ...defaultItem }] })
  showCreateDialog.value = true
}

function addItem() {
  createForm.items.push({ ...defaultItem })
}

function removeItem(index) {
  createForm.items.splice(index, 1)
}

function onMaterialChange(item) {
  const material = materials.value.find(m => m.id === item.material_id)
  if (material) {
    item.unit_price = Number(material.unit_price) || 0
  }
}

async function handleCreate() {
  if (!createForm.warehouse_id) { appStore.showError('请选择仓库'); return }
  if (!createForm.items.length || createForm.items.some(i => !i.material_id)) { appStore.showError('请添加物料'); return }
  
  loading.value = true
  try {
    await api.stockIn.create(createForm)
    appStore.showSuccess('入库成功')
    showCreateDialog.value = false
    loadData()
  } catch (error) { appStore.showError(error.response?.data?.detail || '入库失败') }
  finally { loading.value = false }
}

async function viewDetail(item) {
  try {
    const res = await api.stockIn.get(item.id)
    if (res.code === 200) {
      detailData.value = res.data
      showDetailDialog.value = true
    }
  } catch (error) { appStore.showError('加载详情失败') }
}

onMounted(() => { loadData(); loadOptions() })
</script>
