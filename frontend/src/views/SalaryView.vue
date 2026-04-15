<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { getSalaryOverview, getFilterMeta } from '@/api/chart'
import BarChart from '@/components/charts/BarChart.vue'
import BoxplotChart from '@/components/charts/BoxplotChart.vue'
import AiResultDialog from '@/components/AiResultDialog.vue'
import { explainChart } from '@/api/ai'
import type { SalaryOverview, FilterMeta } from '@/types/chart'
import { downloadImage } from '@/utils/export'
import { downloadMarkdown, downloadPdf, type ExportPageData } from '@/utils/pageExport'

const loading = ref(false)
const error = ref<string | null>(null)
const data = ref<SalaryOverview | null>(null)
const meta = ref<FilterMeta | null>(null)

const filters = ref({
  job_level: '',
  city: '',
  company_size: '',
  industry: '',
})

async function fetchData() {
  loading.value = true
  error.value = null
  try {
    const params: Record<string, string> = {}
    if (filters.value.job_level) params.job_level = filters.value.job_level
    if (filters.value.city) params.city = filters.value.city
    if (filters.value.company_size) params.company_size = filters.value.company_size
    if (filters.value.industry) params.industry = filters.value.industry
    data.value = await getSalaryOverview(params)
  } catch (err: any) {
    error.value = err.message || '加载失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

async function fetchMeta() {
  try {
    meta.value = await getFilterMeta()
  } catch (err: any) {
    console.error('Failed to load filter meta:', err)
  }
}

onMounted(() => {
  fetchMeta()
  fetchData()
})

watch(filters, fetchData, { deep: true })

const sizeChartData = () => {
  return (data.value?.by_company_size || [])
    .map((item) => ({ name: item.company_size, value: item.avg_salary }))
    .reverse()
}

const industryChartData = () => {
  return (data.value?.by_industry || [])
    .map((item) => ({ name: item.industry, value: item.avg_salary }))
    .reverse()
}

const isEmpty = () => {
  return !data.value || (!data.value.boxplot_by_level.length && !data.value.by_company_size.length && !data.value.by_industry.length)
}

const boxplotRef = ref<InstanceType<typeof BoxplotChart> | null>(null)
const sizeChartRef = ref<InstanceType<typeof BarChart> | null>(null)
const industryChartRef = ref<InstanceType<typeof BarChart> | null>(null)

function handleExportChart(type: 'boxplot' | 'size' | 'industry') {
  let url = ''
  let filename = ''
  if (type === 'boxplot') {
    url = boxplotRef.value?.getImageURL() || ''
    filename = 'salary_boxplot_chart.png'
  } else if (type === 'size') {
    url = sizeChartRef.value?.getImageURL() || ''
    filename = 'salary_size_chart.png'
  } else if (type === 'industry') {
    url = industryChartRef.value?.getImageURL() || ''
    filename = 'salary_industry_chart.png'
  }
  if (url) downloadImage(url, filename)
}

// AI 解读
const aiDialogVisible = ref(false)
const aiTitle = ref('AI 解读')
const aiContent = ref('')
const aiLoading = ref(false)
const aiError = ref<string | null>(null)
const aiContext = ref('')

async function handleAiExplain() {
  aiDialogVisible.value = true
  aiLoading.value = true
  aiError.value = null
  aiContent.value = ''
  try {
    const res = await explainChart({
      page: 'salary',
      filters: {
        job_level: filters.value.job_level || undefined,
        city: filters.value.city || undefined,
        company_size: filters.value.company_size || undefined,
        industry: filters.value.industry || undefined,
      },
    })
    if (res.success) {
      aiContent.value = res.analysis_text
      aiContext.value = res.used_context || ''
    } else {
      aiError.value = res.message
    }
  } catch (err: any) {
    aiError.value = err.message || '请求失败'
  } finally {
    aiLoading.value = false
  }
}

function buildExportData(): ExportPageData {
  const d = data.value!
  const now = new Date().toLocaleString('zh-CN')
  const filterItems: string[] = []
  if (filters.value.job_level) filterItems.push(`岗位级别 = ${filters.value.job_level}`)
  if (filters.value.city) filterItems.push(`城市 = ${filters.value.city}`)
  if (filters.value.company_size) filterItems.push(`公司规模 = ${filters.value.company_size}`)
  if (filters.value.industry) filterItems.push(`行业 = ${filters.value.industry}`)

  const images: { name: string; url: string }[] = []
  const boxUrl = boxplotRef.value?.getImageURL()
  const sizeUrl = sizeChartRef.value?.getImageURL()
  const industryUrl = industryChartRef.value?.getImageURL()
  if (boxUrl) images.push({ name: '岗位级别薪资分布', url: boxUrl })
  if (sizeUrl) images.push({ name: '公司规模平均薪资对比', url: sizeUrl })
  if (industryUrl) images.push({ name: '行业平均薪资 TOP 10', url: industryUrl })

  return {
    title: 'Salary Analysis',
    exportedAt: now,
    filters: filterItems.length ? filterItems.join('，') : '全部',
    kpis: [
      { label: '最低薪资', value: `$${d.salary_stats.min}K` },
      { label: '最高薪资', value: `$${d.salary_stats.max}K` },
      { label: '平均薪资', value: `$${d.salary_stats.avg}K` },
      { label: '中位数', value: `$${d.salary_stats.median}K` },
      { label: 'Q1', value: `$${d.salary_stats.q1}K` },
      { label: 'Q3', value: `$${d.salary_stats.q3}K` },
    ],
    images,
    tables: [
      {
        title: '岗位级别薪资分布明细',
        headers: ['岗位级别', '最低值', 'Q1', '中位数', 'Q3', '最高值'],
        rows: d.boxplot_by_level.map((b) => [b.level, `$${b.min}K`, `$${b.q1}K`, `$${b.median}K`, `$${b.q3}K`, `$${b.max}K`]),
      },
    ],
    aiAnalysis: aiContent.value || undefined,
  }
}

async function handleExportMarkdown() {
  if (!data.value) return
  downloadMarkdown(buildExportData())
}

async function handleExportPdf() {
  if (!data.value) return
  await downloadPdf(buildExportData())
}
</script>

<template>
  <div class="salary-view view-container">
    <div class="page-header-bar">
      <h3 class="page-title">薪资分析</h3>
      <div class="header-actions">
        <el-dropdown split-button type="success" plain @click="handleExportChart('boxplot')">
          导出图表
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="handleExportChart('boxplot')">岗位级别薪资分布图</el-dropdown-item>
              <el-dropdown-item @click="handleExportChart('size')">公司规模薪资对比图</el-dropdown-item>
              <el-dropdown-item @click="handleExportChart('industry')">行业薪资对比图</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="primary" plain :loading="aiLoading" @click="handleAiExplain">AI 解读当前页面</el-button>
      </div>
    </div>

    <el-alert v-if="error" :title="error" type="error" show-icon closable class="error-alert" />

    <div v-if="loading" class="loading-wrap">
      <el-skeleton :rows="8" animated />
    </div>

    <div v-else-if="isEmpty()" class="empty-wrap">暂无数据</div>

    <template v-else-if="data">
      <!-- Filters -->
      <el-card shadow="never" class="filter-card">
        <el-row :gutter="12">
          <el-col :xs="24" :sm="12" :md="6">
            <el-select v-model="filters.job_level" placeholder="全部岗位级别" clearable style="width: 100%">
              <el-option v-for="l in meta?.job_levels" :key="l" :label="l" :value="l" />
            </el-select>
          </el-col>
          <el-col :xs="24" :sm="12" :md="6">
            <el-input v-model="filters.city" placeholder="输入城市名筛选" clearable />
          </el-col>
          <el-col :xs="24" :sm="12" :md="6">
            <el-select v-model="filters.company_size" placeholder="全部公司规模" clearable style="width: 100%">
              <el-option v-for="s in meta?.company_sizes" :key="s" :label="s" :value="s" />
            </el-select>
          </el-col>
          <el-col :xs="24" :sm="12" :md="6">
            <el-select v-model="filters.industry" placeholder="全部行业" clearable style="width: 100%">
              <el-option v-for="i in meta?.industries" :key="i" :label="i" :value="i" />
            </el-select>
          </el-col>
        </el-row>
      </el-card>

      <!-- Row 1 -->
      <el-row :gutter="16" class="chart-row">
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <BoxplotChart ref="boxplotRef" :data="data.boxplot_by_level" title="岗位级别薪资分布" />
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <BarChart ref="sizeChartRef" :data="sizeChartData()" title="公司规模平均薪资对比" color="#e6a23c" />
          </el-card>
        </el-col>
      </el-row>

      <!-- Row 2 -->
      <el-row :gutter="16" class="chart-row">
        <el-col :xs="24" :md="16">
          <el-card shadow="never" class="chart-card">
            <BarChart ref="industryChartRef" :data="industryChartData()" title="行业平均薪资 TOP 10" color="#909399" />
          </el-card>
        </el-col>
        <el-col :xs="24" :md="8">
          <el-card shadow="never" class="stats-card">
            <div class="stats-title">整体薪资统计</div>
            <div class="stats-list">
              <div class="stat-item">
                <span class="label">最低薪资</span>
                <span class="value">${{ data.salary_stats.min }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">最高薪资</span>
                <span class="value">${{ data.salary_stats.max }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">平均薪资</span>
                <span class="value">${{ data.salary_stats.avg }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">中位数</span>
                <span class="value">${{ data.salary_stats.median }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">Q1</span>
                <span class="value">${{ data.salary_stats.q1 }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">Q3</span>
                <span class="value">${{ data.salary_stats.q3 }}K</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- Table -->
      <el-row class="table-row">
        <el-col :span="24">
          <el-card shadow="never" class="table-card">
            <template #header>
              <span class="card-title">岗位级别薪资分布明细</span>
            </template>
            <el-table :data="data.boxplot_by_level" stripe size="default" style="width: 100%">
              <el-table-column prop="level" label="岗位级别" min-width="160" />
              <el-table-column prop="min" label="最低值" width="110">
                <template #default="scope"> ${{ scope.row.min }}K </template>
              </el-table-column>
              <el-table-column prop="q1" label="Q1" width="110">
                <template #default="scope"> ${{ scope.row.q1 }}K </template>
              </el-table-column>
              <el-table-column prop="median" label="中位数" width="110">
                <template #default="scope"> ${{ scope.row.median }}K </template>
              </el-table-column>
              <el-table-column prop="q3" label="Q3" width="110">
                <template #default="scope"> ${{ scope.row.q3 }}K </template>
              </el-table-column>
              <el-table-column prop="max" label="最高值" width="110">
                <template #default="scope"> ${{ scope.row.max }}K </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </template>

    <AiResultDialog
      v-model:visible="aiDialogVisible"
      :title="aiTitle"
      :content="aiContent"
      :loading="aiLoading"
      :error="aiError"
      :used-context="aiContext"
    />
  </div>
</template>

<style scoped>
.chart-row {
  margin-bottom: 16px;
}

.chart-row .el-col {
  margin-bottom: 16px;
}

.table-row {
  margin-bottom: 16px;
}

.table-card {
  width: 100%;
}

.card-title {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.stats-card {
  height: 100%;
  min-height: 360px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.stats-title {
  text-align: center;
  font-size: 14px;
  color: #303133;
  margin-bottom: 24px;
}

.stats-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background-color: #f5f7fa;
  border-radius: 6px;
}

.stat-item .label {
  font-size: 13px;
  color: #606266;
}

.stat-item .value {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>
