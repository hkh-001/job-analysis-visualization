<script setup lang="ts">
import { ref } from 'vue'
import { chatWithAi, getDashboardSummaryAi } from '@/api/ai'
import { getDashboardSummary } from '@/api/dashboard'
import { getCityOverview, getSalaryOverview, getSkillsOverview } from '@/api/chart'
import type { ChatMessage } from '@/types/ai'
import type { DashboardSummary } from '@/types/api'
import type { CityOverview, SalaryOverview, SkillsOverview } from '@/types/chart'
import BarChart from '@/components/charts/BarChart.vue'
import { copyToClipboard, downloadText } from '@/utils/export'
import { downloadMarkdown, downloadPdf, type ExportPageData } from '@/utils/pageExport'
import { ElMessage } from 'element-plus'

const messages = ref<ChatMessage[]>([
  {
    role: 'assistant',
    content: '你好！我是本系统的数据分析助手。你可以问我关于岗位数据的问题，例如：\n• 当前平均薪资是多少？\n• 哪些城市岗位最多？\n• 最热门技能有哪些？\n• 帮我总结当前看板',
  },
])
const input = ref('')
const loading = ref(false)
const error = ref<string | null>(null)

type InsightType = 'salary' | 'city' | 'skills' | 'dashboard' | 'general'

const insightType = ref<InsightType>('general')
const insightLoading = ref(false)
const dashboardData = ref<DashboardSummary | null>(null)
const cityData = ref<CityOverview | null>(null)
const salaryData = ref<SalaryOverview | null>(null)
const skillsData = ref<SkillsOverview | null>(null)

function classifyIntent(text: string): InsightType {
  const t = text.toLowerCase()
  if (/薪资|工资|salary|收入|薪水/.test(t)) return 'salary'
  if (/城市|地点|city|地区|地方/.test(t)) return 'city'
  if (/技能|技术|skill|会什么|掌握/.test(t)) return 'skills'
  if (/总结|summary|概况|概览|看板|dashboard/.test(t)) return 'dashboard'
  return 'general'
}

async function loadInsight(type: InsightType) {
  insightType.value = type
  if (type === 'general') return
  insightLoading.value = true
  try {
    if (type === 'dashboard') {
      dashboardData.value = await getDashboardSummary()
    } else if (type === 'city') {
      cityData.value = await getCityOverview({ limit: 10 })
    } else if (type === 'salary') {
      salaryData.value = await getSalaryOverview()
    } else if (type === 'skills') {
      skillsData.value = await getSkillsOverview({ limit: 10 })
    }
  } catch (err: any) {
    console.error('Insight load failed:', err)
  } finally {
    insightLoading.value = false
  }
}

async function sendMessage() {
  const text = input.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  input.value = ''
  loading.value = true
  error.value = null

  const intent = classifyIntent(text)
  loadInsight(intent)

  try {
    const history = messages.value
      .slice(1, messages.value.length - 1)
      .filter((m) => (m.role === 'user' || m.role === 'assistant') && m.content?.trim())
      .slice(-8)

    const res = await chatWithAi({
      message: text,
      page: 'ai',
      filters: {},
      history,
    })

    if (res.success) {
      messages.value.push({ role: 'assistant', content: res.reply, used_context: res.used_context })
    } else {
      messages.value.push({ role: 'assistant', content: `请求失败：${res.message}` })
    }
  } catch (err: any) {
    const errMsg = formatAiError(err)
    error.value = errMsg
    messages.value.push({ role: 'assistant', content: `请求失败：${errMsg}` })
  } finally {
    loading.value = false
  }
}

async function quickSummary() {
  if (loading.value) return
  messages.value.push({ role: 'user', content: '帮我总结当前看板' })
  loading.value = true
  error.value = null
  loadInsight('dashboard')

  try {
    const res = await getDashboardSummaryAi()
    if (res.success) {
      messages.value.push({ role: 'assistant', content: res.summary, used_context: 'Dashboard 汇总数据' })
    } else {
      messages.value.push({ role: 'assistant', content: `请求失败：${res.message}` })
    }
  } catch (err: any) {
    const errMsg = formatAiError(err)
    error.value = errMsg
    messages.value.push({ role: 'assistant', content: `请求失败：${errMsg}` })
  } finally {
    loading.value = false
  }
}

function useExample(text: string) {
  input.value = text
  sendMessage()
}

function formatAiError(err: any): string {
  const msg = err?.message || '未知错误'
  if (typeof msg === 'string' && (msg.includes('Network Error') || msg.includes('fetch') || msg.includes('Failed to fetch'))) {
    return '当前网络异常，请检查连接后重试。'
  }
  return msg
}

async function copyAllChat() {
  const text = messages.value
    .filter((m) => m.role === 'user' || m.role === 'assistant')
    .map((m) => `${m.role === 'user' ? '用户' : 'AI'}：${m.content}`)
    .join('\n\n')
  const ok = await copyToClipboard(text)
  if (ok) ElMessage.success('已复制对话到剪贴板')
  else ElMessage.error('复制失败')
}

function exportChatMd() {
  const lines = messages.value
    .filter((m) => m.role === 'user' || m.role === 'assistant')
    .map((m) => `## ${m.role === 'user' ? '用户' : 'AI'}\n\n${m.content}`)
  const md = `# AI 对话记录\n\n${lines.join('\n\n')}\n`
  downloadText(md, 'ai_chat_history.md')
}

function buildExportData(): ExportPageData {
  const now = new Date().toLocaleString('zh-CN')
  const dialogText = messages.value
    .filter((m) => m.role === 'user' || m.role === 'assistant')
    .map((m) => `${m.role === 'user' ? '用户' : 'AI'}：${m.content}`)
    .join('\n\n')

  return {
    title: 'AI Assistant',
    exportedAt: now,
    kpis: [
      { label: '当前对话轮数', value: String(messages.value.filter((m) => m.role === 'user').length) },
      { label: '数据洞察类型', value: insightType.value === 'salary' ? '薪资分析' : insightType.value === 'city' ? '城市分析' : insightType.value === 'skills' ? '技能分析' : insightType.value === 'dashboard' ? 'Dashboard' : '通用问答' },
    ],
    aiAnalysis: dialogText,
  }
}

async function handleExportMarkdown() {
  downloadMarkdown(buildExportData())
}

async function handleExportPdf() {
  await downloadPdf(buildExportData())
}

// Insight computed helpers
const cityJobsChartData = () => {
  return (cityData.value?.top_cities_by_jobs || [])
    .map((item) => ({
      name: item.state ? `${item.city}, ${item.state}` : item.city,
      value: item.job_count,
    }))
    .reverse()
}

const topSkillsChartData = () => {
  return (skillsData.value?.top_skills || [])
    .map((item) => ({ name: item.skill_name, value: item.job_count }))
    .reverse()
}

const salarySizeChartData = () => {
  return (salaryData.value?.by_company_size || [])
    .map((item) => ({ name: item.company_size, value: item.avg_salary }))
    .reverse()
}
</script>

<template>
  <div class="ai-view">
    <h3 class="page-title">AI 智能分析助手</h3>

    <el-alert
      v-if="error"
      :title="error"
      type="error"
      show-icon
      closable
      class="error-alert"
      @close="error = null"
    />

    <div class="main-row">
      <!-- Left: Chat -->
      <el-card shadow="never" class="chat-panel">
        <div class="quick-btns">
          <div class="quick-left">
            <span class="hint">快捷提问：</span>
            <el-button size="small" @click="useExample('当前平均薪资是多少？')">平均薪资</el-button>
            <el-button size="small" @click="useExample('哪些城市岗位最多？')">热门城市</el-button>
            <el-button size="small" @click="useExample('最热门技能有哪些？')">热门技能</el-button>
            <el-button size="small" type="primary" plain @click="quickSummary">总结看板</el-button>
          </div>
          <div class="quick-right">
            <el-button size="small" text @click="copyAllChat">复制对话</el-button>
            <el-button size="small" text @click="exportChatMd">导出 Markdown</el-button>
            <el-button size="small" text @click="handleExportMarkdown">导出摘要 (MD)</el-button>
            <el-button size="small" text @click="handleExportPdf">导出摘要 (PDF)</el-button>
          </div>
        </div>

        <div class="messages">
          <div
            v-for="(msg, idx) in messages"
            :key="idx"
            class="message-row"
            :class="msg.role"
          >
            <div class="avatar">{{ msg.role === 'user' ? '我' : 'AI' }}</div>
            <div>
              <div class="bubble">{{ msg.content }}</div>
              <div v-if="msg.used_context" class="msg-context">
                <el-tag size="small" type="info">数据来源：{{ msg.used_context }}</el-tag>
              </div>
            </div>
          </div>
          <div v-if="loading" class="message-row assistant">
            <div class="avatar">AI</div>
            <div class="bubble loading-bubble">
              <el-icon class="is-loading"><Loading /></el-icon>
              思考中...
            </div>
          </div>
        </div>

        <div class="input-area">
          <el-input
            v-model="input"
            placeholder="输入你的问题..."
            :disabled="loading"
            @keyup.enter="sendMessage"
          >
            <template #append>
              <el-button :loading="loading" @click="sendMessage">发送</el-button>
            </template>
          </el-input>
        </div>
      </el-card>

      <!-- Right: Insight -->
      <el-card shadow="never" class="insight-panel" v-loading="insightLoading">
        <template #header>
          <div class="insight-header">
            <span>数据洞察</span>
            <el-tag size="small" type="info">
              {{ insightType === 'salary' ? '薪资分析' : insightType === 'city' ? '城市分析' : insightType === 'skills' ? '技能分析' : insightType === 'dashboard' ? 'Dashboard' : '通用问答' }}
            </el-tag>
          </div>
        </template>

        <!-- General welcome -->
        <div v-if="insightType === 'general'" class="insight-welcome">
          <el-empty description="在左侧提问后，相关数据图表将在此联动展示">
            <template #image>
              <div style="font-size: 48px; color: #c0c4cc;">📊</div>
            </template>
          </el-empty>
          <div class="tips">
            <div class="tip-title">你可以尝试询问：</div>
            <ul>
              <li>当前平均薪资是多少？</li>
              <li>哪些城市岗位最多？</li>
              <li>最热门技能有哪些？</li>
              <li>帮我总结当前看板</li>
            </ul>
          </div>
        </div>

        <!-- Dashboard -->
        <div v-else-if="insightType === 'dashboard' && dashboardData">
          <el-row :gutter="12" class="kpi-row">
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">总岗位数</div>
                <div class="kpi-value">{{ dashboardData.kpi.total_jobs.toLocaleString() }}</div>
              </div>
            </el-col>
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">平均薪资</div>
                <div class="kpi-value">${{ dashboardData.kpi.avg_salary }}K</div>
              </div>
            </el-col>
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">覆盖城市</div>
                <div class="kpi-value">{{ dashboardData.kpi.city_count }}</div>
              </div>
            </el-col>
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">覆盖公司</div>
                <div class="kpi-value">{{ dashboardData.kpi.company_count.toLocaleString() }}</div>
              </div>
            </el-col>
          </el-row>
          <div class="insight-section">
            <div class="section-title">热门城市 TOP 5</div>
            <div class="tag-list">
              <el-tag v-for="c in dashboardData.top_cities.slice(0, 5)" :key="c.city" size="small" class="insight-tag">
                {{ c.state ? `${c.city}, ${c.state}` : c.city }} ({{ c.job_count }})
              </el-tag>
            </div>
          </div>
          <div class="insight-section">
            <div class="section-title">热门技能 TOP 5</div>
            <div class="tag-list">
              <el-tag v-for="s in dashboardData.top_skills.slice(0, 5)" :key="s.skill_name" size="small" class="insight-tag">
                {{ s.skill_name }} ({{ s.job_count }})
              </el-tag>
            </div>
          </div>
        </div>

        <!-- City -->
        <div v-else-if="insightType === 'city' && cityData">
          <div class="insight-section">
            <BarChart :data="cityJobsChartData()" title="城市岗位数量 TOP 10" color="#409eff" />
          </div>
        </div>

        <!-- Skills -->
        <div v-else-if="insightType === 'skills' && skillsData">
          <div class="insight-section">
            <BarChart :data="topSkillsChartData()" title="热门技能 TOP 10" color="#67c23a" />
          </div>
        </div>

        <!-- Salary -->
        <div v-else-if="insightType === 'salary' && salaryData">
          <el-row :gutter="12" class="kpi-row">
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">最低薪资</div>
                <div class="kpi-value">${{ salaryData.salary_stats.min }}K</div>
              </div>
            </el-col>
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">最高薪资</div>
                <div class="kpi-value">${{ salaryData.salary_stats.max }}K</div>
              </div>
            </el-col>
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">平均薪资</div>
                <div class="kpi-value">${{ salaryData.salary_stats.avg }}K</div>
              </div>
            </el-col>
            <el-col :span="12" class="kpi-col">
              <div class="kpi-box">
                <div class="kpi-label">中位数</div>
                <div class="kpi-value">${{ salaryData.salary_stats.median }}K</div>
              </div>
            </el-col>
          </el-row>
          <div class="insight-section">
            <BarChart :data="salarySizeChartData()" title="公司规模平均薪资对比" color="#e6a23c" />
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.ai-view {
  width: 100%;
}

.main-row {
  display: flex;
  gap: 16px;
  align-items: stretch;
}

.chat-panel {
  flex: 0 0 45%;
  display: flex;
  flex-direction: column;
  min-height: 640px;
}

.insight-panel {
  flex: 1 1 55%;
  min-height: 640px;
}

.insight-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 500;
}

.quick-btns {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
}

.quick-left {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.quick-right {
  display: flex;
  align-items: center;
  gap: 4px;
}

.hint {
  font-size: 13px;
  color: #606266;
}

.messages {
  flex: 1;
  min-height: 360px;
  max-height: 520px;
  overflow-y: auto;
  padding: 8px 0;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message-row {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.message-row.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background-color: #409eff;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  flex-shrink: 0;
}

.message-row.user .avatar {
  background-color: #67c23a;
}

.bubble {
  max-width: 80%;
  padding: 10px 14px;
  border-radius: 8px;
  background-color: #f5f7fa;
  color: #303133;
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
}

.message-row.user .bubble {
  background-color: #e6f7ff;
}

.loading-bubble {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #909399;
}

.input-area {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.insight-welcome {
  text-align: center;
  padding: 24px 0;
}

.tips {
  margin-top: 16px;
  text-align: left;
  display: inline-block;
  color: #606266;
  font-size: 14px;
}

.tip-title {
  font-weight: 500;
  margin-bottom: 8px;
  color: #303133;
}

.tips ul {
  padding-left: 18px;
  margin: 0;
  line-height: 1.8;
}

.kpi-row {
  margin-bottom: 16px;
}

.kpi-col {
  margin-bottom: 12px;
}

.kpi-box {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 14px;
  text-align: center;
}

.kpi-label {
  font-size: 13px;
  color: #606266;
  margin-bottom: 6px;
}

.kpi-value {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.insight-section {
  margin-bottom: 16px;
}

.section-title {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 10px;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.insight-tag {
  margin-right: 0;
}

.msg-context {
  margin-top: 6px;
}
</style>
