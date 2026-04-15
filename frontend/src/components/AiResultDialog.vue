<script setup lang="ts">
import { computed } from 'vue'
import { copyToClipboard, downloadText } from '@/utils/export'
import { ElMessage } from 'element-plus'

const props = defineProps<{
  visible: boolean
  title: string
  content: string
  loading: boolean
  error: string | null
  usedContext?: string
}>()

const emit = defineEmits<{
  (e: 'update:visible', val: boolean): void
}>()

const dialogVisible = computed({
  get: () => props.visible,
  set: (val) => emit('update:visible', val),
})

async function handleCopy() {
  const ok = await copyToClipboard(props.content)
  if (ok) ElMessage.success('已复制到剪贴板')
  else ElMessage.error('复制失败')
}

function handleExport() {
  downloadText(props.content, 'ai_analysis.txt')
}
</script>

<template>
  <el-dialog v-model="dialogVisible" :title="title" width="600px" align-center>
    <div v-if="loading" class="dialog-loading">
      <el-skeleton :rows="4" animated />
    </div>

    <el-alert v-else-if="error" :title="error" type="error" show-icon :closable="false" />

    <template v-else>
      <div class="analysis-content">{{ content }}</div>
      <div v-if="usedContext" class="context-hint">
        <div class="context-title">数据来源</div>
        <div class="context-body">
          <el-tag size="small" type="info">{{ usedContext }}</el-tag>
          <p class="context-note">本回答基于系统当前页面数据生成，未结合外部信息。</p>
        </div>
      </div>
    </template>

    <template #footer>
      <div class="dialog-footer">
        <div class="footer-left">
          <el-button v-if="content" size="small" text @click="handleCopy">复制内容</el-button>
          <el-button v-if="content" size="small" text @click="handleExport">导出文本</el-button>
        </div>
        <el-button @click="dialogVisible = false">关闭</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<style scoped>
.dialog-loading {
  padding: 12px 0;
}

.analysis-content {
  font-size: 15px;
  line-height: 1.8;
  color: #303133;
  white-space: pre-wrap;
}

.context-hint {
  margin-top: 16px;
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 6px;
}

.context-title {
  font-size: 13px;
  font-weight: 500;
  color: #606266;
  margin-bottom: 8px;
}

.context-body {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.context-note {
  font-size: 12px;
  color: #909399;
  margin: 0;
}

.dialog-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
}

.footer-left {
  display: flex;
  gap: 8px;
}
</style>
