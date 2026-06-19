<template>
  <div class="space-y-6 fade-in">
    <!-- 标题 -->
    <h2 class="text-xl font-bold text-white">统计报表</h2>
    
    <!-- 查询条件 -->
    <div class="glass rounded-xl p-4">
      <div class="flex items-center gap-4">
        <div class="flex items-center gap-2 flex-shrink-0">
          <label class="text-sm text-slate-300 whitespace-nowrap">年份</label>
          <select v-model="query.year" class="input-field !w-28">
            <option v-for="y in years" :key="y" :value="y">{{ y }}年</option>
          </select>
        </div>
        <div class="flex items-center gap-2 flex-shrink-0">
          <label class="text-sm text-slate-300 whitespace-nowrap">月份</label>
          <select v-model="query.month" class="input-field !w-24">
            <option v-for="m in 12" :key="m" :value="m">{{ m }}月</option>
          </select>
        </div>
        <div class="flex items-center gap-2 flex-shrink-0">
          <label class="text-sm text-slate-300 whitespace-nowrap">仓库</label>
          <select v-model="query.warehouse_id" class="input-field !w-32">
            <option :value="null">全部仓库</option>
            <option v-for="w in warehouses" :key="w.id" :value="w.id">{{ w.name }}</option>
          </select>
        </div>
        <button @click="loadReport()" class="btn-primary px-5 py-2.5 flex-shrink-0">生成报表</button>
      </div>
    </div>
    
    <!-- 报表内容 -->
    <div v-if="report" class="space-y-6">
      <!-- 汇总卡片 -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div class="stat-card">
          <div class="flex items-center gap-3">
            <div class="w-12 h-12 rounded-lg bg-emerald-500/20 flex items-center justify-center">
              <svg class="w-6 h-6 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 10l7-7m0 0l7 7m-7-7v18"/>
              </svg>
            </div>
            <div>
              <p class="text-sm text-slate-400">月入库汇总</p>
              <p class="text-2xl font-bold text-emerald-400">¥{{ formatNumber(report.stock_in_summary.total_amount) }}</p>
              <p class="text-xs text-slate-500">{{ report.stock_in_summary.total_records }} 单 / {{ report.stock_in_summary.total_quantity }} 件</p>
            </div>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="flex items-center gap-3">
            <div class="w-12 h-12 rounded-lg bg-blue-500/20 flex items-center justify-center">
              <svg class="w-6 h-6 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 14l-7 7m0 0l-7-7m7 7V3"/>
              </svg>
            </div>
            <div>
              <p class="text-sm text-slate-400">月出库汇总</p>
              <p class="text-2xl font-bold text-blue-400">¥{{ formatNumber(report.stock_out_summary.total_amount) }}</p>
              <p class="text-xs text-slate-500">{{ report.stock_out_summary.total_records }} 单 / {{ report.stock_out_summary.total_quantity }} 件</p>
            </div>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="flex items-center gap-3">
            <div class="w-12 h-12 rounded-lg bg-cyan-500/20 flex items-center justify-center">
              <svg class="w-6 h-6 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/>
              </svg>
            </div>
            <div>
              <p class="text-sm text-slate-400">当前库存总值</p>
              <p class="text-2xl font-bold text-cyan-400">¥{{ formatNumber(currentStockTotal) }}</p>
              <p class="text-xs text-slate-500">{{ currentQuantityTotal }} 件</p>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 入库明细 -->
      <div class="glass rounded-xl p-5">
        <h3 class="text-lg font-medium text-white mb-4">月入库明细</h3>
        <div class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>物料编号</th>
                <th>物料名称</th>
                <th>规格</th>
                <th>单位</th>
                <th>入库数量</th>
                <th>入库金额</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in report.stock_in_summary.items" :key="item.material_id">
                <td class="font-mono text-cyan-400">{{ item.material_code }}</td>
                <td>{{ item.material_name }}</td>
                <td>{{ item.specification || '-' }}</td>
                <td>{{ item.unit_name || '-' }}</td>
                <td class="text-emerald-400">+{{ item.quantity }}</td>
                <td class="text-emerald-400">¥{{ formatNumber(item.amount) }}</td>
              </tr>
              <tr v-if="!report.stock_in_summary.items.length">
                <td colspan="6" class="text-center py-6 text-slate-500">本月无入库记录</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      
      <!-- 出库明细 -->
      <div class="glass rounded-xl p-5">
        <h3 class="text-lg font-medium text-white mb-4">月出库明细</h3>
        <div class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>物料编号</th>
                <th>物料名称</th>
                <th>规格</th>
                <th>单位</th>
                <th>出库数量</th>
                <th>出库金额</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in report.stock_out_summary.items" :key="item.material_id">
                <td class="font-mono text-cyan-400">{{ item.material_code }}</td>
                <td>{{ item.material_name }}</td>
                <td>{{ item.specification || '-' }}</td>
                <td>{{ item.unit_name || '-' }}</td>
                <td class="text-blue-400">-{{ item.quantity }}</td>
                <td class="text-blue-400">¥{{ formatNumber(item.amount) }}</td>
              </tr>
              <tr v-if="!report.stock_out_summary.items.length">
                <td colspan="6" class="text-center py-6 text-slate-500">本月无出库记录</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      
      <!-- 当前库存 -->
      <div class="glass rounded-xl p-5">
        <h3 class="text-lg font-medium text-white mb-4">当前库存汇总</h3>
        <div class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>仓库</th>
                <th>物料种类</th>
                <th>库存总量</th>
                <th>库存总额</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in report.current_stock" :key="item.warehouse_id">
                <td>{{ item.warehouse_name }}</td>
                <td>{{ item.total_items }} 种</td>
                <td>{{ item.total_quantity }} 件</td>
                <td class="text-cyan-400 font-medium">¥{{ formatNumber(item.total_amount) }}</td>
              </tr>
              <tr v-if="!report.current_stock.length">
                <td colspan="4" class="text-center py-6 text-slate-500">暂无库存数据</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      
      <!-- 报表生成时间 -->
      <div class="text-right text-sm text-slate-500">
        报表生成时间：{{ formatDateTime(report.generated_at) }}
      </div>
    </div>
    
    <div v-else class="glass rounded-xl p-12 text-center">
      <svg class="w-16 h-16 mx-auto text-slate-600 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
      </svg>
      <p class="text-slate-400">请选择年月后点击"生成报表"</p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import api from '@/api'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()
const warehouses = ref([])
const report = ref(null)

const currentYear = new Date().getFullYear()
const years = Array.from({ length: 5 }, (_, i) => currentYear - i)

const query = reactive({
  year: currentYear,
  month: new Date().getMonth() + 1,
  warehouse_id: null
})

const currentStockTotal = computed(() => {
  if (!report.value?.current_stock) return 0
  return report.value.current_stock.reduce((sum, item) => sum + Number(item.total_amount), 0)
})

const currentQuantityTotal = computed(() => {
  if (!report.value?.current_stock) return 0
  return report.value.current_stock.reduce((sum, item) => sum + item.total_quantity, 0)
})

function formatNumber(num) {
  if (!num) return '0.00'
  return Number(num).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatDateTime(date) {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

async function loadOptions() {
  try {
    const whRes = await api.warehouses.all()
    if (whRes.code === 200) warehouses.value = whRes.data
  } catch (error) { console.error('加载选项失败:', error) }
}

async function loadReport() {
  try {
    const res = await api.reports.monthly(query)
    if (res.code === 200) {
      report.value = res.data
      appStore.showSuccess('报表生成成功')
    }
  } catch (error) { appStore.showError('生成报表失败') }
}

onMounted(() => { loadOptions() })
</script>
