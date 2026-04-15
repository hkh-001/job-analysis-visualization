<script setup lang="ts">
const version = '1.0.0'
</script>

<template>
  <div class="about-view view-container">
    <div class="page-header-bar">
      <h3 class="page-title">About</h3>
    </div>

    <el-row :gutter="16">
      <el-col :xs="24" :md="16">
        <el-card shadow="never" class="about-card">
          <div class="section">
            <div class="section-title">项目简介</div>
            <p class="section-text">
              本系统是一款面向数据工程师招聘岗位的可视化分析工具，基于真实招聘数据集，提供城市分布、薪资水平、技能需求等多维度分析，并集成 AI 智能解读与问答能力，帮助用户快速洞察就业市场趋势。
            </p>
          </div>

          <div class="section">
            <div class="section-title">核心功能</div>
            <div class="feature-list">
              <div class="feature-item">
                <el-icon color="#409eff"><DataLine /></el-icon>
                <span>Dashboard 总览：KPI、岗位级别分布、热门城市与技能</span>
              </div>
              <div class="feature-item">
                <el-icon color="#67c23a"><OfficeBuilding /></el-icon>
                <span>城市分析：岗位数量与平均薪资 TOP 城市对比</span>
              </div>
              <div class="feature-item">
                <el-icon color="#e6a23c"><Money /></el-icon>
                <span>薪资分析：岗位级别箱线图、公司规模与行业对比</span>
              </div>
              <div class="feature-item">
                <el-icon color="#f56c6c"><Brush /></el-icon>
                <span>技能分析：热门技能排行、技能薪资对比、岗位级别热力图</span>
              </div>
              <div class="feature-item">
                <el-icon color="#909399"><ChatDotRound /></el-icon>
                <span>AI Assistant：图表解读、事实问答、数据总结</span>
              </div>
              <div class="feature-item">
                <el-icon color="#409eff"><Upload /></el-icon>
                <span>数据导入：支持 CSV 导入与自动清洗入库</span>
              </div>
            </div>
          </div>

          <div class="section">
            <div class="section-title">AI 能力说明</div>
            <p class="section-text">
              系统内置 AI 分析助手，基于当前页面数据生成结构化解读。AI 回答严格基于系统提供的数据摘要，不臆测外部信息，并在回答中明确标注数据来源，确保可信与可验证。
            </p>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="8">
        <el-card shadow="never" class="about-card">
          <div class="section">
            <div class="section-title">技术栈</div>
            <div class="tag-list">
              <el-tag size="small">Vue 3</el-tag>
              <el-tag size="small">TypeScript</el-tag>
              <el-tag size="small">Vite</el-tag>
              <el-tag size="small">Element Plus</el-tag>
              <el-tag size="small">ECharts</el-tag>
              <el-tag size="small">FastAPI</el-tag>
              <el-tag size="small">DuckDB</el-tag>
              <el-tag size="small">pandas</el-tag>
              <el-tag size="small">Kimi API</el-tag>
              <el-tag size="small">Tauri</el-tag>
            </div>
          </div>

          <div class="section">
            <div class="section-title">数据集</div>
            <p class="section-text">主数据集：<code>DataEngineer.csv</code></p>
            <p class="section-text small">包含 2,500+ 条数据工程师岗位招聘记录，覆盖城市、公司规模、行业、薪资、技能标签等字段。</p>
          </div>

          <div class="section">
            <div class="section-title">版本信息</div>
            <p class="section-text">Version {{ version }}</p>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.about-view {
  width: 100%;
}

.about-card {
  margin-bottom: 16px;
}

.section {
  margin-bottom: 24px;
}

.section:last-child {
  margin-bottom: 0;
}

.section-title {
  font-size: 15px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 12px;
}

.section-text {
  font-size: 14px;
  line-height: 1.8;
  color: #606266;
  margin: 0;
}

.section-text.small {
  font-size: 13px;
  color: #909399;
  margin-top: 6px;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: #606266;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

code {
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
  color: #303133;
}
</style>
