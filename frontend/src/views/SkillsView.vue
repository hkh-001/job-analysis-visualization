<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { getSkillsOverview, getFilterMeta } from '@/api/chart'
import BarChart from '@/components/charts/BarChart.vue'
import HeatmapChart from '@/components/charts/HeatmapChart.vue'
import AiResultDialog from '@/components/AiResultDialog.vue'
import { explainChart } from '@/api/ai'
import type { SkillsOverview, FilterMeta } from '@/types/chart'
import { downloadImage } from '@/utils/export'
import { downloadMarkdown, downloadPdf, type ExportPageData } from '@/utils/pageExport'

const loading = ref(false)
const error = ref<string | null>(null)
const data = ref<SkillsOverview | null>(null)
const meta = ref<FilterMeta | null>(null)
const selectedLevel = ref('')

async function fetchData() {
  loading.value = true
  error.value = null
  try {
    const params: { job_level?: string } = {}
    if (selectedLevel.value) params.job_level = selectedLevel.value
    data.value = await getSkillsOverview(params)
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

watch(selectedLevel, fetchData)

const topSkillsData = () => {
  return (data.value?.top_skills || [])
    .map((item) => ({ name: item.skill_name, value: item.job_count }))
    .reverse()
}

const salarySkillsData = () => {
  return (data.value?.skill_salary_ranking || [])
    .map((item) => ({ name: item.skill_name, value: item.avg_salary }))
    .reverse()
}

const isEmpty = () => {
  return !data.value || (!data.value.top_skills.length && !data.value.skill_salary_ranking.length && !data.value.heatmap_data.length)
}

const topSkillsChartRef = ref<InstanceType<typeof BarChart> | null>(null)
const salarySkillsChartRef = ref<InstanceType<typeof BarChart> | null>(null)
const heatmapRef = ref<InstanceType<typeof HeatmapChart> | null>(null)

function handleExportChart(type: 'top' | 'salary' | 'heatmap') {
  let url = ''
  let filename = ''
  if (type === 'top') {
    url = topSkillsChartRef.value?.getImageURL() || ''
    filename = 'skills_top_chart.png'
  } else if (type === 'salary') {
    url = salarySkillsChartRef.value?.getImageURL() || ''
    filename = 'skills_salary_chart.png'
  } else if (type === 'heatmap') {
    url = heatmapRef.value?.getImageURL() || ''
    filename = 'skills_heatmap_chart.png'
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
      page: 'skills',
      filters: { job_level: selectedLevel.value || undefined },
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
  const topUrl = topSkillsChartRef.value?.getImageURL()
  const salaryUrl = salarySkillsChartRef.value?.getImageURL()
  const heatmapUrl = heatmapRef.value?.getImageURL()
  if (topUrl) images.push({ name: '热门技能 TOP 15', url: topUrl })
  if (salaryUrl) images.push({ name: '技能平均薪资对比', url: salaryUrl })
  if (heatmapUrl) images.push({ name: '技能-岗位级别薪资热力图', url: heatmapUrl })

  return {
    title: 'Skills Analysis',
    exportedAt: now,
    filters: selectedLevel.value ? `岗位级别 = ${selectedLevel.value}` : '全部',
    images,
    tables: [
      {
        title: '技能热度与薪资明细',
        headers: ['技能名称', '出现频次', '平均薪资'],
        rows: d.skills_table.map((s) => [s.skill_name, s.job_count, `$${s.avg_salary}K`]),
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
  <div class="skills-view view-container">
    <div class="page-header-bar">
      <h3 class="page-title">技能分析</h3>
      <div class="header-actions">
        <el-dropdown split-button type="success" plain @click="handleExportChart('top')">
          导出图表
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="handleExportChart('top')">热门技能图</el-dropdown-item>
              <el-dropdown-item @click="handleExportChart('salary')">技能薪资对比图</el-dropdown-item>
              <el-dropdown-item @click="handleExportChart('heatmap')">技能热力图</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="primary" plain :loading="aiLoading" @click="handleAiExplain">AI 解读当前页面</el-button>
      </div>
    </div>

    <el-card shadow="never" class="filter-card">
      <el-select v-model="selectedLevel" placeholder="全部岗位级别" clearable style="width: 200px">
        <el-option v-for="l in meta?.job_levels" :key="l" :label="l" :value="l" />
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
            <BarChart ref="topSkillsChartRef" :data="topSkillsData()" title="热门技能 TOP 15" color="#409eff" />
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card shadow="never" class="chart-card">
            <BarChart ref="salarySkillsChartRef" :data="salarySkillsData()" title="技能平均薪资对比" color="#67c23a" />
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="16" class="chart-row">
        <el-col :span="24">
          <el-card shadow="never" class="chart-card">
            <HeatmapChart
              ref="heatmapRef"
              :data="data.heatmap_data"
              :x-labels="data.heatmap_x"
              :y-labels="data.heatmap_y"
              title="技能-岗位级别薪资热力图"
            />
          </el-card>
        </el-col>
      </el-row>

      <el-row class="table-row">
        <el-col :span="24">
          <el-card shadow="never" class="table-card">
            <template #header>
              <span class="card-title">技能热度与薪资明细</span>
            </template>
            <el-table :data="data.skills_table" stripe size="default" style="width: 100%">
              <el-table-column prop="skill_name" label="技能名称" min-width="180" />
              <el-table-column prop="job_count" label="出现频次" width="140" />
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
