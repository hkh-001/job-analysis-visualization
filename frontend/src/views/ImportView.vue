<script setup lang="ts">
import { onMounted } from 'vue'
import { useImportStore } from '@/stores/import'
import { Check, Warning, Document, Collection, Timer } from '@element-plus/icons-vue'

const store = useImportStore()

onMounted(() => {
  store.fetchDatasetInfo()
})

async function handleImport() {
  if (store.loadingImport) return
  await store.runImport()
  await store.fetchDatasetInfo()
}
</script>

<template>
  <div class="import-view view-container">
    <div class="page-header-bar">
      <h3 class="page-title">数据导入</h3>
    </div>

    <el-alert
      v-if="store.error"
      :title="store.error"
      type="error"
      show-icon
      closable
      class="error-alert"
      @close="store.error = null"
    />

    <!-- Dataset Info Card -->
    <el-card class="info-card" shadow="never" v-loading="store.loadingInspect">
      <template #header>
        <div class="card-header">
          <el-icon><Document /></el-icon>
          <span>主数据集信息</span>
        </div>
      </template>

      <div v-if="store.datasetInfo">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="数据集路径" :span="2">{{ store.datasetInfo.dataset_path }}</el-descriptions-item>
          <el-descriptions-item label="文件是否存在">
            <el-tag :type="store.datasetInfo.dataset_exists ? 'success' : 'danger'">
              {{ store.datasetInfo.dataset_exists ? '存在' : '不存在' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="原始记录数">{{ store.datasetInfo.raw_row_count.toLocaleString() }}</el-descriptions-item>
          <el-descriptions-item label="原始字段数">{{ store.datasetInfo.raw_columns.length }}</el-descriptions-item>
          <el-descriptions-item label="数据库状态">
            <el-tag :type="store.datasetInfo.db_initialized ? 'success' : 'info'">
              {{ store.datasetInfo.db_initialized ? '已初始化' : '未初始化' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="当前数据库记录">
            jobs: {{ store.datasetInfo.jobs_cleaned_count.toLocaleString() }} / skills: {{ store.datasetInfo.job_skills_count.toLocaleString() }}
          </el-descriptions-item>
        </el-descriptions>

        <div class="field-list">
          <div class="field-label">原始字段列表：</div>
          <el-tag v-for="col in store.datasetInfo.raw_columns" :key="col" size="small" class="field-tag">
            {{ col }}
          </el-tag>
        </div>
      </div>

      <div v-else class="empty-wrap">暂无数据集信息</div>
    </el-card>

    <!-- Import Action -->
    <el-card class="action-card" shadow="never">
      <template #header>
        <div class="card-header">
          <el-icon><Collection /></el-icon>
          <span>默认导入</span>
        </div>
      </template>

      <p class="action-desc">
        点击下方按钮，将默认主数据集 <strong>DataEngineer.csv</strong> 读取、清洗并写入 DuckDB 数据库。
        导入过程会覆盖已有的旧数据。
      </p>

      <el-button
        type="primary"
        size="large"
        :loading="store.loadingImport"
        :disabled="store.loadingImport || store.loadingInspect"
        @click="handleImport"
      >
        {{ store.loadingImport ? '导入中...' : '开始导入' }}
      </el-button>
    </el-card>

    <!-- Import Result -->
    <el-card v-if="store.importResult" class="result-card" shadow="never">
      <template #header>
        <div class="card-header">
          <el-icon :size="18" :color="store.importResult.success ? '#67c23a' : '#f56c6c'">
            <component :is="store.importResult.success ? Check : Warning" />
          </el-icon>
          <span>导入结果</span>
        </div>
      </template>

      <el-result
        :icon="store.importResult.success ? 'success' : 'error'"
        :title="store.importResult.success ? '导入成功' : '导入失败'"
        :sub-title="store.importResult.message"
      />

      <el-descriptions :column="3" border v-if="store.importResult.success">
        <el-descriptions-item label="原始记录数">{{ store.importResult.total_rows.toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="成功导入数">{{ store.importResult.imported_rows.toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="薪资解析成功">{{ store.importResult.salary_parsed_rows.toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="薪资解析失败">{{ store.importResult.salary_failed_rows.toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="技能标签总数">{{ store.importResult.total_skill_tags.toLocaleString() }}</el-descriptions-item>
        <el-descriptions-item label="唯一技能数">{{ store.importResult.unique_skills }}</el-descriptions-item>
        <el-descriptions-item label="耗时">
          <el-icon><Timer /></el-icon>
          {{ store.importResult.duration_ms }} ms
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<style scoped>
.import-view {
  max-width: 900px;
}

.info-card,
.action-card,
.result-card {
  margin-bottom: 16px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

.field-list {
  margin-top: 16px;
}

.field-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

.field-tag {
  margin-right: 8px;
  margin-bottom: 6px;
}

.action-desc {
  font-size: 14px;
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.6;
}

.empty-wrap {
  padding: 32px 0;
  text-align: center;
  color: #909399;
  font-size: 14px;
}
</style>
