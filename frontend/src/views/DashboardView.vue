<script setup lang="ts">
import { onMounted, computed, ref } from 'vue'
import { useDashboardStore } from '@/stores/dashboard'
import RingChart from '@/components/charts/RingChart.vue'
import BarChart from '@/components/charts/BarChart.vue'
import AiResultDialog from '@/components/AiResultDialog.vue'
import { explainChart } from '@/api/ai'
import { downloadImage } from '@/utils/export'
import { downloadMarkdown, downloadPdf, type ExportPageData } from '@/utils/pageExport'

const store = useDashboardStore()

onMounted(() => {
  store.fetchSummary()
})

const levelChartData = computed(() => {
  return (
    store.summary?.job_level_distribution.map((item) => ({
      name: item.level,
      value: item.count,
    })) || []
  )
})

const cityChartData = computed(() => {
  return (
    store.summary?.top_cities
      .map((item) => ({
        name: item.state ? `${item.city}, ${item.state}` : item.city,
        value: item.job_count,
      }))
      .reverse() || []
  )
})

const skillChartData = computed(() => {
  return (
    store.summary?.top_skills
      .map((item) => ({
        name: item.skill_name,
        value: item.job_count,
      }))
      .reverse() || []
  )
})

const levelChartRef = ref<InstanceType<typeof RingChart> | null>(null)
const cityChartRef = ref<InstanceType<typeof BarChart> | null>(null)
const skillChartRef = ref<InstanceType<typeof BarChart> | null>(null)

function handleExportChart(type: 'level' | 'city' | 'skill') {
  let url = ''
  let filename = ''
  if (type === 'level') {
    url = levelChartRef.value?.getImageURL() || ''
    filename = 'dashboard_level_chart.png'
  } else if (type === 'city') {
    url = cityChartRef.value?.getImageURL() || ''
    filename = 'dashboard_city_chart.png'
  } else if (type === 'skill') {
    url = skillChartRef.value?.getImageURL() || ''
    filename = 'dashboard_skill_chart.png'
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
    const res = await explainChart({ page: 'dashboard' })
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
  const s = store.summary!
  const now = new Date().toLocaleString('zh-CN')
  const images: { name: string; url: string }[] = []
  const levelUrl = levelChartRef.value?.getImageURL()
  const cityUrl = cityChartRef.value?.getImageURL()
  const skillUrl = skillChartRef.value?.getImageURL()
  if (levelUrl) images.push({ name: '岗位级别分布', url: levelUrl })
  if (cityUrl) images.push({ name: '热门城市 TOP 10', url: cityUrl })
  if (skillUrl) images.push({ name: '热门技能 TOP 10', url: skillUrl })

  return {
    title: 'Dashboard',
    exportedAt: now,
    kpis: [
      { label: '总岗位数', value: s.kpi.total_jobs.toLocaleString() },
      { label: '平均薪资', value: `$${s.kpi.avg_salary}K` },
      { label: '覆盖城市数', value: s.kpi.city_count.toString() },
      { label: '覆盖公司数', value: s.kpi.company_count.toLocaleString() },
    ],
    images,
    tables: [
      {
        title: '热门城市 TOP 10',
        headers: ['城市', '岗位数量'],
        rows: s.top_cities.slice(0, 10).map((c) => [c.state ? `${c.city}, ${c.state}` : c.city, c.job_count]),
      },
      {
        title: '热门技能 TOP 10',
        headers: ['技能', '岗位数量'],
        rows: s.top_skills.slice(0, 10).map((s) => [s.skill_name, s.job_count]),
      },
    ],
    aiAnalysis: aiContent.value || undefined,
  }
}

async function handleExportMarkdown() {
  if (!store.summary) return
  downloadMarkdown(buildExportData())
}

async function handleExportPdf() {
  if (!store.summary) return
  await downloadPdf(buildExportData())
}
</script>

<template>
  <div class="dashboard-view view-container">
    <div v-if="store.loading" class="loading-wrap">
      <el-skeleton :rows="8" animated />
    </div>

    <el-alert v-else-if="store.error" :title="store.error" type="error" show-icon closable class="error-alert" />

    <template v-else-if="store.summary">
      <div class="page-header-bar">
        <h3 class="page-title">Dashboard</h3>
        <div class="header-actions">
          <el-dropdown split-button type="success" plain @click="handleExportChart('level')">
            导出图表
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleExportChart('level')">岗位级别分布图</el-dropdown-item>
                <el-dropdown-item @click="handleExportChart('city')">热门城市图</el-dropdown-item>
                <el-dropdown-item @click="handleExportChart('skill')">热门技能图</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-dropdown split-button type="warning" plain @click="handleExportMarkdown">
            导出摘要
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleExportMarkdown">导出 Markdown</el-dropdown-item>
                <el-dropdown-item @click="handleExportPdf">导出 PDF</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button type="primary" plain :loading="aiLoading" @click="handleAiExplain">AI 解读当前页面</el-button>
        </div>
      </div>

      <el-alert
        :closable="false"
        type="info"
        show-icon
        class="intro-alert"
        title="系统简介"
        description="本系统基于 2,500+ 条数据工程师岗位招聘数据，提供多维可视化分析与 AI 智能解读，助力洞察就业市场趋势。"
      />

      <!-- KPI Cards -->
      <el-row :gutter="16" class="kpi-row">
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-label">总岗位数</div>
            <div class="kpi-value">{{ store.summary.kpi.total_jobs.toLocaleString() }}</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-label">平均薪资</div>
            <div class="kpi-value">${{ store.summary.kpi.avg_salary }}K</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-label">覆盖城市数</div>
            <div class="kpi-value">{{ store.summary.kpi.city_count }}</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6">
          <el-card class="kpi-card" shadow="hover">
            <div class="kpi-label">覆盖公司数</div>
            <div class="kpi-value">{{ store.summary.kpi.company_count.toLocaleString() }}</div>
          </el-card>
        </el-col>
      </el-row>

      <!-- Charts Row 1 -->
      <el-row :gutter="16" class="chart-row" align="stretch">
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <RingChart ref="levelChartRef" :data="levelChartData" title="岗位级别分布" />
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <BarChart ref="cityChartRef" :data="cityChartData" title="热门城市 TOP 10" color="#67c23a" />
          </el-card>
        </el-col>
      </el-row>

      <!-- Charts Row 2 -->
      <el-row :gutter="16" class="chart-row" align="stretch">
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <BarChart ref="skillChartRef" :data="skillChartData" title="热门技能 TOP 10" color="#e6a23c" />
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="stats-card">
            <div class="stats-title">薪资统计摘要</div>
            <div class="stats-list">
              <div class="stat-item">
                <span class="label">最低薪资</span>
                <span class="value">${{ store.summary.salary_stats.min }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">最高薪资</span>
                <span class="value">${{ store.summary.salary_stats.max }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">平均薪资</span>
                <span class="value">${{ store.summary.salary_stats.avg }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">中位数</span>
                <span class="value">${{ store.summary.salary_stats.median }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">Q1</span>
                <span class="value">${{ store.summary.salary_stats.q1 }}K</span>
              </div>
              <div class="stat-item">
                <span class="label">Q3</span>
                <span class="value">${{ store.summary.salary_stats.q3 }}K</span>
              </div>
            </div>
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
.intro-alert {
  margin-bottom: 16px;
}

.kpi-row {
  margin-bottom: 16px;
}

.kpi-card {
  text-align: center;
  margin-bottom: 16px;
}

.kpi-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

.kpi-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.chart-row {
  margin-bottom: 16px;
}

.chart-row .el-col {
  margin-bottom: 16px;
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
  margin-bottom: 32px;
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
