<template>
  <div class="space-y-6 fade-in">
    <!-- 标题 -->
    <h2 class="text-xl font-bold text-white">库存查询</h2>
    
    <!-- 搜索栏 -->
    <div class="glass rounded-xl p-4">
      <div class="flex items-center gap-3">
        <select v-model="search.warehouse_id" class="input-field !w-40 flex-shrink-0">
          <option :value="null">全部仓库</option>
          <option v-for="w in warehouses" :key="w.id" :value="w.id">{{ w.name }}</option>
        </select>
        <input v-model="search.material_code" type="text" class="input-field !w-40 flex-shrink-0" placeholder="物料编号" />
        <input v-model="search.material_name" type="text" class="input-field !w-40 flex-shrink-0" placeholder="物料名称" />
        <input v-model="search.specification" type="text" class="input-field !w-40 flex-shrink-0" placeholder="规格型号" />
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
              <th>仓库</th>
              <th>物料编号</th>
              <th>物料名称</th>
              <th>规格型号</th>
              <th>单位</th>
              <th>库存数量</th>
              <th>单价</th>
              <th>库存金额</th>
              <th>更新时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in list" :key="item.id">
              <td>{{ item.warehouse_name }}</td>
              <td class="font-mono text-cyan-400">{{ item.material_code }}</td>
              <td>{{ item.material_name }}</td>
              <td>{{ item.material_spec || '-' }}</td>
              <td>{{ item.unit_name || '-' }}</td>
              <td class="font-bold" :class="item.quantity > 0 ? 'text-emerald-400' : 'text-slate-500'">{{ item.quantity }}</td>
              <td>¥{{ item.unit_price }}</td>
              <td class="text-emerald-400 font-medium">¥{{ Number(item.total_amount).toFixed(2) }}</td>
              <td class="text-slate-400 text-sm">{{ formatDateTime(item.updated_at) }}</td>
            </tr>
            <tr v-if="!list.length">
              <td colspan="9" class="text-center py-8 text-slate-500">暂无库存数据</td>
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
    
    <!-- 库存预警 -->
    <div class="glass rounded-xl p-5">
      <h3 class="text-lg font-medium text-white mb-4 flex items-center gap-2">
        <svg class="w-5 h-5 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
        </svg>
        库存预警
      </h3>
      
      <div v-if="lowStockList.length" class="space-y-2">
        <div 
          v-for="item in lowStockList" 
          :key="item.id"
          class="flex items-center justify-between p-3 rounded-lg bg-amber-500/10 border border-amber-500/30"
        >
          <div>
            <p class="text-white font-medium">{{ item.material_name }} <span class="text-slate-400 text-sm">({{ item.material_code }})</span></p>
            <p class="text-sm text-slate-400">{{ item.warehouse_name }}</p>
          </div>
          <div class="text-right">
            <p class="text-amber-400 font-bold">{{ item.quantity }}</p>
            <p class="text-xs text-slate-500">低于安全库存</p>
          </div>
        </div>
      </div>
      <div v-else class="text-center py-6 text-slate-500">
        暂无库存预警
      </div>
    </div>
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
const warehouses = ref([])
const lowStockList = ref([])

const search = reactive({ warehouse_id: null, material_code: '', material_name: '', specification: '' })

const totalPages = computed(() => Math.ceil(total.value / pageSize.value) || 1)

function formatDateTime(date) {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

async function loadData() {
  try {
    const res = await api.stocks.list({ page: page.value, page_size: pageSize.value, ...search })
    if (res.code === 200) { list.value = res.data.list; total.value = res.data.total }
  } catch (error) { appStore.showError('加载数据失败') }
}

async function loadOptions() {
  try {
    const whRes = await api.warehouses.all()
    if (whRes.code === 200) warehouses.value = whRes.data
  } catch (error) { console.error('加载选项失败:', error) }
}

async function loadLowStock() {
  try {
    const res = await api.stocks.lowStock()
    if (res.code === 200) lowStockList.value = res.data
  } catch (error) { console.error('加载预警失败:', error) }
}

function resetSearch() {
  Object.assign(search, { warehouse_id: null, material_code: '', material_name: '', specification: '' })
  page.value = 1
  loadData()
}

onMounted(() => { loadData(); loadOptions(); loadLowStock() })
</script>
