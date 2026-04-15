<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { getCityOverview, getFilterMeta } from '@/api/chart'
import BarChart from '@/components/charts/BarChart.vue'
import AiResultDialog from '@/components/AiResultDialog.vue'
import { explainChart } from '@/api/ai'
import type { CityOverview, FilterMeta } from '@/types/chart'
import { downloadImage } from '@/utils/export'
import { downloadMarkdown, downloadPdf, type ExportPageData } from '@/utils/pageExport'

const loading = ref(false)
const error = ref<string | null>(null)
const data = ref<CityOverview | null>(null)
const meta = ref<FilterMeta | null>(null)
const selectedState = ref('')

async function fetchData() {
  loading.value = true
  error.value = null
  try {
    const params: { state?: string } = {}
    if (selectedState.value) params.state = selectedState.value
    data.value = await getCityOverview(params)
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

watch(selectedState, fetchData)

const jobsChartData = () => {
  return (data.value?.top_cities_by_jobs || [])
    .map((item) => ({
      name: item.state ? `${item.city}, ${item.state}` : item.city,
      value: item.job_count,
    }))
    .reverse()
}

const salaryChartData = () => {
  return (data.value?.top_cities_by_salary || [])
    .map((item) => ({
      name: item.state ? `${item.city}, ${item.state}` : item.city,
      value: item.avg_salary,
    }))
    .reverse()
}

const isEmpty = () => {
  return !data.value || (!data.value.top_cities_by_jobs.length && !data.value.top_cities_by_salary.length)
}

const jobsChartRef = ref<InstanceType<typeof BarChart> | null>(null)
const salaryChartRef = ref<InstanceType<typeof BarChart> | null>(null)

function handleExportChart(type: 'jobs' | 'salary') {
  const url = type === 'jobs' ? jobsChartRef.value?.getImageURL() || '' : salaryChartRef.value?.getImageURL() || ''
  const filename = type === 'jobs' ? 'city_jobs_chart.png' : 'city_salary_chart.png'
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
      page: 'city',
      filters: { state: selectedState.value || undefined },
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
  const images: { name: string; url: string }[] = []
  const jobsUrl = jobsChartRef.value?.getImageURL()
  const salaryUrl = salaryChartRef.value?.getImageURL()
  if (jobsUrl) images.push({ name: '城市岗位数量 TOP 15', url: jobsUrl })
  if (salaryUrl) images.push({ name: '城市平均薪资 TOP 15', url: salaryUrl })

  return {
    title: 'City Analysis',
    exportedAt: now,
    filters: selectedState.value ? `州 = ${selectedState.value}` : '全部',
    images,
    tables: [
      {
        title: '城市岗位与薪资明细',
        headers: ['城市', '岗位数量', '平均薪资'],
        rows: d.city_table.map((c) => [c.state ? `${c.city}, ${c.state}` : c.city, c.job_count, `$${c.avg_salary}K`]),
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
  <div class="city-view view-container">
    <div class="page-header-bar">
      <h3 class="page-title">城市分析</h3>
      <div class="header-actions">
        <el-dropdown split-button type="success" plain @click="handleExportChart('jobs')">
          导出图表
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="handleExportChart('jobs')">城市岗位数量图</el-dropdown-item>
              <el-dropdown-item @click="handleExportChart('salary')">城市平均薪资图</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="primary" plain :loading="aiLoading" @click="handleAiExplain">AI 解读当前页面</el-button>
      </div>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-select v-model="selectedState" placeholder="全部州" clearable style="width: 180px">
        <el-option v-for="s in meta?.states" :key="s" :label="s" :value="s" />
      </el-select>
    </el-card>

    <el-alert v-if="error" :title="error" type="error" show-icon closable class="error-alert" />

    <div v-if="loading" class="loading-wrap">
      <el-skeleton :rows="8" animated />
    </div>

    <div v-else-if="isEmpty()" class="empty-wrap">暂无数据</div>

    <template v-else-if="data">
      <el-row :gutter="16" class="chart-row">
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <BarChart ref="jobsChartRef" :data="jobsChartData()" title="城市岗位数量 TOP 15" color="#409eff" />
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <BarChart ref="salaryChartRef" :data="salaryChartData()" title="城市平均薪资 TOP 15" color="#67c23a" />
          </el-card>
        </el-col>
      </el-row>

      <el-row class="table-row">
        <el-col :span="24">
          <el-card shadow="never" class="table-card">
            <template #header>
              <span class="card-title">城市岗位与薪资明细</span>
            </template>
            <el-table :data="data.city_table" stripe size="default" style="width: 100%">
              <el-table-column prop="city" label="城市名" min-width="180">
                <template #default="scope">
                  {{ scope.row.state ? `${scope.row.city}, ${scope.row.state}` : scope.row.city }}
                </template>
              </el-table-column>
              <el-table-column prop="job_count" label="岗位数量" width="140" />
              <el-table-column prop="avg_salary" label="平均薪资" width="140">
                <template #default="scope"> ${{ scope.row.avg_salary }}K </template>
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

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>
